"""Deney 6 — Dekoherens: Lindblad (QuTiP) dinamiği ve devre üzerinde Loschmidt yankısı."""

from __future__ import annotations

import math

import numpy as np
import qutip
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister
from qiskit.quantum_info import DensityMatrix, Kraus
from scipy.optimize import curve_fit

from .. import measurement as M
from ..analysis import bloch_vector, l1_coherence, purity, reduced
from ..config import ConfigError, StateSpec
from ..results import Analysis, Distribution, HypothesisOutcome, Series, StateSnapshot
from ..stats import rmse
from ..states import dirac_notation, preparation_circuit, target_statevector
from .base import CircuitSpec, Experiment, ParamSpec
from .common import fmt


def lindblad_ops(t1: float, t2: float) -> list[qutip.Qobj]:
    """Tek qubit çöküş operatörleri. Taban durum |0⟩ (Qiskit kuralı) ↔ qutip basis(2,0)."""
    gamma1 = 1.0 / t1
    gamma_phi = max(1.0 / t2 - 1.0 / (2 * t1), 0.0)
    ops = [math.sqrt(gamma1) * qutip.destroy(2)]  # |1⟩ → |0⟩ (enerji kaybı)
    if gamma_phi > 0:
        ops.append(math.sqrt(gamma_phi / 2) * qutip.sigmaz())  # saf faz bozumu
    return ops


def single_qubit_kraus(t1: float, t2: float, t: float) -> Kraus:
    """QuTiP Lindblad propagatöründen t anındaki tek-qubit kanalının Kraus temsili."""
    if t <= 0:
        return Kraus(np.eye(2, dtype=complex))
    S = qutip.propagator(qutip.qzero(2), t, lindblad_ops(t1, t2))
    ks = [k.full() for k in qutip.to_kraus(S)]
    return Kraus([k for k in ks if np.linalg.norm(k) > 1e-12])


def evolve_state(rho0: DensityMatrix, t1: float, t2: float, t: float) -> DensityMatrix:
    """Her qubite bağımsız (yerel) Lindblad kanalı uygulanır."""
    n = int(round(math.log2(rho0.dim)))
    ch = single_qubit_kraus(t1, t2, t)
    rho = rho0
    for q in range(n):
        rho = rho.evolve(ch, qargs=[q])
    return rho


class DecoherenceExperiment(Experiment):
    id = "decoherence"
    title = "Dekoherens"
    default_qubits = 3
    summary = "Çevreyle etkileşim (T1, T2) altında koherens kaybı; GHZ durumunda boyutla hızlanan dekoherens."
    uses_state = True
    default_state = StateSpec(kind="ghz", theta=math.pi / 2, phi=0.0)
    params = (
        ParamSpec("t1", "T1 — enerji gevşeme süresi [µs]", "float", 50.0, 1.0, 1000.0, 1.0),
        ParamSpec("t2", "T2 — faz uyumu süresi [µs]", "float", 30.0, 1.0, 2000.0, 1.0),
        ParamSpec("t_max", "Azami bekleme süresi [µs]", "float", 60.0, 1.0, 5000.0, 1.0),
        ParamSpec("points", "Zaman noktası sayısı", "int", 11, 3, 41),
    )

    def extra_validate(self, cfg):
        p = self.p(cfg)
        if p["t2"] > 2 * p["t1"]:
            raise ConfigError("Fiziksel kısıt ihlali: T2 ≤ 2·T1 olmalıdır.")

    def run_options(self, cfg):
        p = self.p(cfg)
        return {"idle_relaxation": (p["t1"], p["t2"])}

    def _times(self, cfg):
        p = self.p(cfg)
        return np.linspace(0.0, p["t_max"], p["points"])

    def _echo_circuit(self, cfg, t: float) -> QuantumCircuit:
        n = cfg.n_qubits
        prep = preparation_circuit(cfg.state, n)
        qc = QuantumCircuit(QuantumRegister(n, "q"), ClassicalRegister(n, "c"))
        qc.compose(prep, range(n), inplace=True)
        qc.barrier()
        if t > 0:
            for q in range(n):
                qc.delay(float(t), q, unit="us")
        qc.barrier()
        qc.compose(prep.inverse(), range(n), inplace=True)
        qc.measure(range(n), range(n))
        return qc

    def build(self, cfg):
        specs = []
        for i, t in enumerate(self._times(cfg)):
            specs.append(CircuitSpec(f"t={t:.1f}µs", self._echo_circuit(cfg, float(t)), meta={"t": float(t), "i": i}))
        return specs

    def representative_circuit(self, cfg):
        n = cfg.n_qubits
        qc = QuantumCircuit(n)
        qc.compose(preparation_circuit(cfg.state, n), range(n), inplace=True)
        for q in range(n):
            qc.delay(float(self.p(cfg)["t_max"]), q, unit="us")
        return qc

    def snapshots(self, cfg, backend):
        p = self.p(cfg)
        sv = target_statevector(cfg.state, cfg.n_qubits)
        rho0 = DensityMatrix(sv)
        rho_t = evolve_state(rho0, p["t1"], p["t2"], p["t_max"])
        out = [
            StateSnapshot("t = 0 (ideal)", rho0.data, sv.data),
            StateSnapshot(f"t = {p['t_max']:.1f} µs (Lindblad/QuTiP)", rho_t.data, None, noisy=True),
        ]
        if backend is not None and not backend.is_hardware:
            try:
                dm = backend.density_matrix(self.representative_circuit(cfg), **self.run_options(cfg))
            except Exception:
                dm = None
            if dm is not None:
                out.append(StateSnapshot(f"t = {p['t_max']:.1f} µs ({backend.name})", dm, None, noisy=True))
        return out

    def mathematics(self, cfg):
        return r"""
**Açık sistem dinamiği (Lindblad denklemi).**
$$\dot\rho=-\tfrac{i}{\hbar}[H,\rho]+\sum_k\Big(L_k\rho L_k^\dagger-\tfrac12\{L_k^\dagger L_k,\rho\}\Big),$$
$L_1=\sqrt{\gamma_1}\,\sigma_-$ (enerji kaybı, $\gamma_1=1/T_1$), $L_2=\sqrt{\gamma_\phi/2}\,\sigma_z$ (saf faz bozumu, $\gamma_\phi=1/T_2-1/(2T_1)$).
Fiziksel kısıt: $T_2\le 2T_1$.

**Tek qubit çözümü.**
$$\rho_{11}(t)=\rho_{11}(0)\,e^{-t/T_1},\qquad \rho_{01}(t)=\rho_{01}(0)\,e^{-t/T_2}.$$
Popülasyonlar (Z bileşeni) $T_1$ ile, koherens (Bloch vektörünün xy bileşeni) $T_2$ ile söner.

**Çok-qubit — boyut etkisi.** Her qubit bağımsız çevreyle etkileşirse kanal $\mathcal E_t^{\otimes n}$ olur. GHZ durumunun
$|0^n\rangle\langle1^n|$ koherensi
$$|\rho_{0^n,1^n}(t)|=\tfrac12\,e^{-n t/T_2}$$
yani $n$ kat hızlı söner: makroskobik süperpozisyonlar pratikte gözlenemez.

**Deneysel ölçüt — Loschmidt yankısı.** $U_{\text{hazırlık}}$, bekleme $t$, $U^\dagger_{\text{hazırlık}}$ ve ölçüm:
$$F(t)=P(0^n)=\langle\psi|\rho(t)|\psi\rangle .$$
Kuramsal eğri, QuTiP ile hesaplanan tek-qubit Lindblad propagatörünün Kraus temsili $n$ qubite yerel olarak uygulanarak bulunur.
Simülatörde bekleme (`delay`) Aer termal gevşeme kanalına çevrilir; gerçek donanımda bekleme fiziksel olarak gerçekleşir.
"""

    def hypothesis(self, cfg):
        n = cfg.n_qubits
        return (
            "**H₁:** Çevreyle etkileşim süperpozisyonun faz ilişkisini (koherens) zamanla yok eder; Loschmidt sadakati F(t) "
            "Lindblad modelinin (T1, T2) öngörüsünü izler.\n\n"
            + (
                f"**H₂ (boyut ölçeklemesi):** {n}-qubit GHZ koherensi ~e^(−{n}t/T2) biçiminde, tek qubitten ≈{n} kat hızlı söner.\n\n"
                if cfg.state.kind == "ghz" and n > 1
                else ""
            )
            + "**H₀:** Koherens zamanla değişmez (izole sistem).\n\n"
            "**Ölçüt:** Hazırlık-ve-ölçüm (SPAM) hataları için F_deney ≈ a·F_teori + b uydurulduktan sonra artık RMSE ≤ 3σ_ort + 0.02 "
            "(eğri biçimi uyumlu) ve F(t_maks) < F(0) − 3σ."
        )

    def analyze(self, cfg, records):
        p = self.p(cfg)
        n = cfg.n_qubits
        t1, t2 = p["t1"], p["t2"]
        sv = target_statevector(cfg.state, n)
        rho0 = DensityMatrix(sv)
        times = [r.meta["t"] for r in records]
        F_exp = [M.prob_all_zero(r.counts, range(n)) for r in records]
        F_err = [M.proportion_se(f, r.shots) for f, r in zip(F_exp, records)]
        F_th, coh, pur = [], [], []
        c0 = l1_coherence(rho0) or 1.0
        for t in times:
            rho_t = evolve_state(rho0, t1, t2, t)
            F_th.append(float(np.real(sv.data.conj() @ rho_t.data @ sv.data)))
            coh.append(l1_coherence(rho_t) / c0)
            pur.append(purity(rho_t))

        # QuTiP mesolve ile q0'ın Bloch yörüngesi (yerel kanal ⇒ indirgenmiş dinamik doğrudur)
        r0 = reduced(sv, [0]).data
        rho_q = qutip.Qobj(r0)
        tlist = np.linspace(0, p["t_max"], 121)
        res = qutip.mesolve(qutip.qzero(2), rho_q, tlist, lindblad_ops(t1, t2), e_ops=[qutip.sigmax(), qutip.sigmay(), qutip.sigmaz()])
        # QuTiP'te sigmaz basis(2,0)=+1 → Qiskit |0⟩ ile aynı işaret
        bx, by, bz = (np.real(np.asarray(e)) for e in res.expect)
        traj = list(zip(bx.tolist(), by.tolist(), bz.tolist()))

        series = [
            Series("Loschmidt sadakati F(t) = P(0…0)", times, F_exp, F_th, F_err, "bekleme t [µs]", "olasılık", "sadakat"),
            Series("göreli l1-koherens C(t)/C(0) (teori)", times, None, coh, None, "bekleme t [µs]", "oran", "koherens"),
            Series("saflık Tr ρ² (teori)", times, None, pur, None, "bekleme t [µs]", "oran", "koherens"),
            Series("q0 ⟨X⟩ (QuTiP mesolve)", list(tlist), None, list(bx), None, "t [µs]", "beklenen değer", "bloch"),
            Series("q0 ⟨Y⟩ (QuTiP mesolve)", list(tlist), None, list(by), None, "t [µs]", "beklenen değer", "bloch"),
            Series("q0 ⟨Z⟩ (QuTiP mesolve)", list(tlist), None, list(bz), None, "t [µs]", "beklenen değer", "bloch"),
        ]
        ns = sorted({1, 2, 3, 5, 10, n})
        tt = np.linspace(0, p["t_max"], 61)
        for k in ns:
            series.append(Series(f"GHZ koherensi n={k}: e^(−{k}t/T2)", list(tt), None, list(np.exp(-k * tt / t2)), None, "t [µs]", "|ρ₀₁| / |ρ₀₁(0)|", "olcekleme"))

        def model(t, a, tau, c):
            return c + a * np.exp(-t / tau)

        def fit_tau(ys):
            try:
                popt, _ = curve_fit(model, times, ys, p0=[max(ys[0] - ys[-1], 1e-3), max(t2 / max(n, 1), 1e-3), ys[-1]],
                                    bounds=([0, 1e-6, -0.1], [1.5, 1e6, 1.1]), maxfev=20000)
                return float(popt[1])
            except Exception:
                return float("nan")

        tau_exp, tau_th = fit_tau(np.array(F_exp)), fit_tau(np.array(F_th))
        err = rmse(F_exp, F_th)
        # SPAM-dayanıklı karşılaştırma: F_deney ≈ a·F_teori + b (hazırlık/ölçüm hataları sabit ölçek ve kayma üretir)
        A = np.column_stack([F_th, np.ones(len(F_th))])
        (spam_a, spam_b), *_ = np.linalg.lstsq(A, np.array(F_exp), rcond=None)
        resid = rmse(F_exp, spam_a * np.array(F_th) + spam_b)
        sig = float(np.mean(F_err)) if F_err else 0.0
        drop = F_exp[0] - F_exp[-1]
        drop_sig = 3 * math.sqrt(F_err[0] ** 2 + F_err[-1] ** 2) if F_err else 0.0
        shape_ok = resid <= 3 * sig + 0.02 and spam_a > 0.3
        supported = bool(shape_ok and drop > drop_sig)
        metrics = {
            "T1 [µs]": t1, "T2 [µs]": t2, "γ_φ (saf faz bozumu) [1/µs]": max(1 / t2 - 1 / (2 * t1), 0.0),
            "F(0) deney": F_exp[0], "F(t_maks) deney": F_exp[-1], "F(t_maks) teori": F_th[-1],
            "RMSE(F_deney, F_teori)": err, "ortalama standart hata": sig,
            "SPAM ölçeği a (F_deney ≈ a·F_teori + b)": float(spam_a), "SPAM kayması b": float(spam_b),
            "SPAM-düzeltilmiş artık RMSE": resid,
            "uydurulan sönüm süresi τ (deney) [µs]": tau_exp, "uydurulan sönüm süresi τ (teori) [µs]": tau_th,
            "T2/n [µs]": t2 / n,
        }
        table = [
            {"t_us": t, "F_deney": a, "F_teori": b, "standart_hata": e, "l1_koherens_oran": c, "saflik": pu}
            for t, a, b, e, c, pu in zip(times, F_exp, F_th, F_err, coh, pur)
        ]
        inf = [
            f"Başlangıç durumu: {dirac_notation(sv.data, n)}.",
            f"Sadakat F, {F_exp[0]:.3f}'ten {F_exp[-1]:.3f}'e düştü (teori {F_th[-1]:.3f}); uydurulan sönüm süresi τ ≈ {fmt(tau_exp, 2)} µs.",
            "Popülasyonlar (Z) T1 ile, koherenslar T2 ile söner: çevre hesaplama bazını 'tercih edilen' (gösterge/pointer) baz olarak seçer.",
        ]
        if cfg.state.kind == "ghz" and n > 1:
            inf.append(
                f"{n}-qubit GHZ durumunda koherens ~e^(−{n}t/T2) ile söner (T2/n = {t2 / n:.1f} µs). Süperpozisyonun "
                "boyutu büyüdükçe çevreye 'sızan' bilgi artar; makroskobik süperpozisyonların gözlenmemesi böyle açıklanır."
            )
        inf.append(
            "Dekoherens, girişimin neden kaybolduğunu açıklar; ancak indirgenmiş durum yalnızca 'uygun' (köşegen) bir karışıma "
            "dönüşür. Tek bir ölçümde neden belirli bir sonucun gerçekleştiği (ölçüm problemi) bu hesapla çözülmez — "
            "bu, deneyle değil yorumla ilgili açık bir sorudur."
        )
        if not cfg.noise.is_ideal:
            inf.append("Ek kapı gürültüsü, t = 0'da bile F < 1 olmasına yol açar (hazırlık ve geri-alma kapılarının hatası).")
        return Analysis(
            metrics=metrics,
            distributions=[Distribution(records[0].label, records[0].counts, records[0].theory),
                           Distribution(records[-1].label, records[-1].counts, None)],
            series=series,
            tables={"zaman_serisi": table},
            hypothesis=HypothesisOutcome(
                "Koherens, Lindblad (T1, T2) modeline uygun biçimde zamanla söner.",
                "SPAM-düzeltilmiş artık RMSE ≤ 3σ + 0.02, a > 0.3 ve anlamlı sadakat düşüşü",
                supported,
                f"artık RMSE = {resid:.4f} (eşik {3 * sig + 0.02:.4f}), a = {spam_a:.3f}, b = {spam_b:.3f}; "
                f"ham RMSE = {err:.4f}; düşüş = {drop:.4f} (eşik {drop_sig:.4f})",
            ),
            summary=f"{len(records)} bekleme süresinde Loschmidt yankısı ölçüldü (T1 = {t1} µs, T2 = {t2} µs). "
            f"F: {F_exp[0]:.3f} → {F_exp[-1]:.3f}; RMSE(deney, teori) = {err:.4f}.",
            inferences=inf,
            bloch={"q0 başlangıç": [bloch_vector(reduced(sv, [0]))], "q0 t_maks (QuTiP)": [traj[-1]]},
            trajectories={"q0 Lindblad yörüngesi": traj},
        )
