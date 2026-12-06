"""Görselleştirme: Bloch küresi, yoğunluk matrisi, durum vektörü, histogram, devre, eğriler.

Plotly figürleri etkileşimlidir (üzerine gelince değer gösterir). Renk rolleri sabittir:
deney verisi = mavi, teori = turuncu, üçüncü seri = su yeşili (renk körlüğü için doğrulanmış sıra).
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence

import numpy as np
import plotly.graph_objects as go

from .results import Series

SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
EXP_COLOR, TH_COLOR = SERIES[0], SERIES[1]
GRID = "rgba(128,128,128,0.18)"
SEQ_BLUE = [[0, "#f4f8fd"], [0.15, "#cce3fd"], [0.4, "#84b9f3"], [0.7, "#2370cd"], [1, "#0e3d7e"]]
DIVERGING = [[0, "#1757ac"], [0.25, "#84b9f3"], [0.5, "#bdbdbd"], [0.75, "#f19a9a"], [1, "#b8282a"]]
MAX_BARS = 48


def _layout(fig: go.Figure, title: str = "", height: int = 380) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, x=0, font=dict(size=15)),
        height=height,
        margin=dict(l=50, r=20, t=50 if title else 20, b=50),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        hovermode="x unified",
        bargap=0.25,
    )
    fig.update_xaxes(showgrid=False, linecolor=GRID)
    fig.update_yaxes(gridcolor=GRID, zeroline=False)
    return fig


def _ordered_keys(counts: Mapping[str, float], theory: Mapping[str, float] | None, max_bars: int) -> list[str]:
    keys = set(counts) | set(theory or {})
    if len(keys) <= max_bars:
        return sorted(keys)
    tot = sum(counts.values()) or 1
    score = {k: max(counts.get(k, 0) / tot, (theory or {}).get(k, 0)) for k in keys}
    return sorted(sorted(keys, key=lambda k: -score[k])[:max_bars])


def histogram_figure(counts: Mapping[str, int], theory: Mapping[str, float] | None = None, title: str = "", max_bars: int = MAX_BARS) -> go.Figure:
    """Deneysel olasılıklar (çubuk) ve teorik olasılıklar (çubuk) yan yana."""
    tot = sum(counts.values()) or 1
    keys = _ordered_keys(counts, theory, max_bars)
    emp = [counts.get(k, 0) / tot for k in keys]
    err = [math.sqrt(max(p * (1 - p), 0) / tot) for p in emp]
    fig = go.Figure()
    fig.add_bar(
        x=keys, y=emp, name="deney", marker_color=EXP_COLOR,
        error_y=dict(type="data", array=err, visible=True, thickness=1, width=2),
        customdata=[counts.get(k, 0) for k in keys],
        hovertemplate="|%{x}⟩<br>deney: %{y:.4f} (%{customdata} sayım)<extra></extra>",
    )
    if theory is not None:
        fig.add_bar(x=keys, y=[theory.get(k, 0.0) for k in keys], name="teori (ideal)", marker_color=TH_COLOR,
                    hovertemplate="|%{x}⟩<br>teori: %{y:.4f}<extra></extra>")
    note = f" (en olası {len(keys)} sonuç)" if len(set(counts) | set(theory or {})) > len(keys) else ""
    _layout(fig, title + note)
    fig.update_layout(barmode="group", hovermode="closest")
    fig.update_xaxes(title="ölçüm sonucu  (c_{n−1} … c_0)", type="category", tickangle=-45 if len(keys) > 8 else 0)
    fig.update_yaxes(title="olasılık", rangemode="tozero")
    return fig


def comparison_histogram(a: Mapping[str, int], b: Mapping[str, int], name_a: str, name_b: str, theory: Mapping[str, float] | None = None, title: str = "") -> go.Figure:
    ta, tb = sum(a.values()) or 1, sum(b.values()) or 1
    keys = _ordered_keys({k: a.get(k, 0) / ta + b.get(k, 0) / tb for k in set(a) | set(b)}, theory, MAX_BARS)
    fig = go.Figure()
    fig.add_bar(x=keys, y=[a.get(k, 0) / ta for k in keys], name=name_a, marker_color=SERIES[0])
    fig.add_bar(x=keys, y=[b.get(k, 0) / tb for k in keys], name=name_b, marker_color=SERIES[2])
    if theory is not None:
        fig.add_bar(x=keys, y=[theory.get(k, 0) for k in keys], name="teori (ideal)", marker_color=SERIES[1])
    _layout(fig, title)
    fig.update_layout(barmode="group", hovermode="closest")
    fig.update_xaxes(title="ölçüm sonucu", type="category")
    fig.update_yaxes(title="olasılık", rangemode="tozero")
    return fig


def series_figures(series: Sequence[Series]) -> list[tuple[str, go.Figure]]:
    """Aynı `group` değerine sahip serileri tek grafikte toplar."""
    groups: dict[str, list[Series]] = {}
    for s in series:
        groups.setdefault(s.group or s.name, []).append(s)
    out = []
    for g, items in groups.items():
        fig = go.Figure()
        for i, s in enumerate(items):
            color = SERIES[(2 * i) % len(SERIES)] if len(items) > 1 else EXP_COLOR
            if s.y_theory is not None:
                fig.add_scatter(
                    x=s.x, y=s.y_theory, mode="lines", name=f"{s.name} — teori" if s.y is not None else s.name,
                    line=dict(color=color if s.y is None else TH_COLOR if len(items) == 1 else color, width=2, dash="dash" if s.y is not None else "solid"),
                )
            if s.y is not None:
                fig.add_scatter(
                    x=s.x, y=s.y, mode="markers+lines" if s.y_theory is None else "markers", name=f"{s.name} — deney",
                    marker=dict(color=color, size=8, line=dict(width=1.5, color="white")),
                    error_y=dict(type="data", array=s.y_err, visible=s.y_err is not None, thickness=1, width=2),
                )
        _layout(fig, "")
        fig.update_xaxes(title=items[0].x_label)
        fig.update_yaxes(title=items[0].y_label)
        out.append((g, fig))
    return out


def _sphere_traces(name_prefix: str = "") -> list[go.BaseTraceType]:
    u, v = np.mgrid[0 : 2 * np.pi : 40j, 0 : np.pi : 20j]
    x, y, z = np.cos(u) * np.sin(v), np.sin(u) * np.sin(v), np.cos(v)
    traces: list[go.BaseTraceType] = [
        go.Surface(x=x, y=y, z=z, opacity=0.08, showscale=False, colorscale=[[0, "#84b9f3"], [1, "#84b9f3"]], hoverinfo="skip")
    ]
    t = np.linspace(0, 2 * np.pi, 100)
    for xs, ys, zs in ((np.cos(t), np.sin(t), 0 * t), (np.cos(t), 0 * t, np.sin(t)), (0 * t, np.cos(t), np.sin(t))):
        traces.append(go.Scatter3d(x=xs, y=ys, z=zs, mode="lines", line=dict(color="rgba(128,128,128,0.35)", width=2), hoverinfo="skip", showlegend=False))
    for (a, b, c), lab in (((0, 0, 1.18), "|0⟩"), ((0, 0, -1.18), "|1⟩"), ((1.18, 0, 0), "|+⟩"), ((0, 1.18, 0), "|+i⟩")):
        traces.append(go.Scatter3d(x=[a], y=[b], z=[c], mode="text", text=[lab], showlegend=False, hoverinfo="skip"))
    for a in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
        traces.append(go.Scatter3d(x=[-a[0], a[0]], y=[-a[1], a[1]], z=[-a[2], a[2]], mode="lines", line=dict(color="rgba(128,128,128,0.35)", width=1), hoverinfo="skip", showlegend=False))
    return traces


def bloch_figure(vectors: Mapping[str, Sequence[tuple[float, float, float]]], trajectories: Mapping[str, Sequence[tuple[float, float, float]]] | None = None,
                 qubit: int | None = None, title: str = "") -> go.Figure:
    """Bloch küresi. `vectors`: {etiket: [q0 vektörü, q1 vektörü, …]}. `qubit` verilirse yalnız o qubit gösterilir."""
    fig = go.Figure(_sphere_traces())
    for i, (label, vecs) in enumerate(vectors.items()):
        color = SERIES[(2 * i) % len(SERIES)]
        idx = [qubit] if qubit is not None else range(len(vecs))
        for q in idx:
            if q >= len(vecs):
                continue
            x, y, z = vecs[q]
            r = math.sqrt(x * x + y * y + z * z)
            name = f"{label} · q{q}"
            fig.add_scatter3d(x=[0, x], y=[0, y], z=[0, z], mode="lines+markers", name=name,
                              line=dict(color=color, width=6), marker=dict(size=[0, 6], color=color),
                              hovertemplate=f"{name}<br>x=%{{x:.3f}}<br>y=%{{y:.3f}}<br>z=%{{z:.3f}}<br>|r|={r:.3f}<extra></extra>")
    for i, (label, pts) in enumerate((trajectories or {}).items()):
        pts = np.asarray(pts)
        fig.add_scatter3d(x=pts[:, 0], y=pts[:, 1], z=pts[:, 2], mode="lines", name=label, line=dict(color=SERIES[(4 + i) % len(SERIES)], width=4))
    fig.update_layout(
        title=dict(text=title, x=0),
        height=460,
        margin=dict(l=0, r=0, t=40 if title else 10, b=0),
        scene=dict(
            xaxis=dict(range=[-1.25, 1.25], title="x", showbackground=False, showgrid=False),
            yaxis=dict(range=[-1.25, 1.25], title="y", showbackground=False, showgrid=False),
            zaxis=dict(range=[-1.25, 1.25], title="z", showbackground=False, showgrid=False),
            aspectmode="cube",
            camera=dict(eye=dict(x=1.4, y=1.1, z=0.8)),
        ),
        legend=dict(orientation="h", y=-0.02),
    )
    return fig


def basis_labels(n: int) -> list[str]:
    return [format(i, f"0{n}b") for i in range(2**n)]


def density_matrix_figure(rho: np.ndarray, part: str = "abs", title: str = "") -> go.Figure:
    """Yoğunluk matrisi ısı haritası. part ∈ {'abs', 'real', 'imag', 'phase'}."""
    rho = np.asarray(rho)
    n = int(round(math.log2(rho.shape[0])))
    labels = basis_labels(n)
    if part == "abs":
        z, cs, zmin, zmax, ttl = np.abs(rho), SEQ_BLUE, 0, max(float(np.abs(rho).max()), 1e-12), "|ρ_ij|"
    elif part == "real":
        m = max(float(np.abs(rho.real).max()), 1e-12)
        z, cs, zmin, zmax, ttl = rho.real, DIVERGING, -m, m, "Re ρ_ij"
    elif part == "imag":
        m = max(float(np.abs(rho.imag).max()), 1e-12)
        z, cs, zmin, zmax, ttl = rho.imag, DIVERGING, -m, m, "Im ρ_ij"
    else:
        z = np.where(np.abs(rho) > 1e-9, np.angle(rho), np.nan)
        cs, zmin, zmax, ttl = "Twilight", -math.pi, math.pi, "arg ρ_ij [rad]"
    custom = np.dstack([rho.real, rho.imag])
    fig = go.Figure(go.Heatmap(
        z=z, x=labels, y=labels, colorscale=cs, zmin=zmin, zmax=zmax, colorbar=dict(title=ttl), customdata=custom,
        xgap=1 if n <= 4 else 0, ygap=1 if n <= 4 else 0,
        hovertemplate="⟨%{y}|ρ|%{x}⟩<br>= %{customdata[0]:.4f} %{customdata[1]:+.4f}i<extra></extra>",
    ))
    fig.update_layout(title=dict(text=title, x=0), height=min(640, 260 + 18 * 2**n), margin=dict(l=60, r=20, t=40, b=60))
    fig.update_yaxes(autorange="reversed", type="category", title="satır ⟨i|")
    fig.update_xaxes(type="category", title="sütun |j⟩", tickangle=-45 if n > 3 else 0)
    return fig


def density_matrix_3d(rho: np.ndarray, title: str = "") -> go.Figure:
    """'Şehir' benzeri 3B yüzey: |ρ_ij| yüksekliği, faz rengi."""
    rho = np.asarray(rho)
    n = int(round(math.log2(rho.shape[0])))
    fig = go.Figure(go.Surface(z=np.abs(rho), surfacecolor=np.angle(rho), colorscale="Twilight", cmin=-math.pi, cmax=math.pi,
                               colorbar=dict(title="faz"), x=list(range(2**n)), y=list(range(2**n))))
    fig.update_layout(title=dict(text=title, x=0), height=460, margin=dict(l=0, r=0, t=40, b=0),
                      scene=dict(xaxis_title="j", yaxis_title="i", zaxis_title="|ρ_ij|"))
    return fig


def statevector_figure(sv: np.ndarray, title: str = "", max_terms: int = 64, tol: float = 1e-9) -> go.Figure:
    """Durum vektörü: çubuk yüksekliği |c_b|², renk arg(c_b) (dairesel faz ölçeği)."""
    sv = np.asarray(sv)
    n = int(round(math.log2(sv.size)))
    idx = [i for i in range(sv.size) if abs(sv[i]) > tol]
    if len(idx) > max_terms:
        idx = sorted(sorted(idx, key=lambda i: -abs(sv[i]))[:max_terms])
    labels = [format(i, f"0{n}b") for i in idx]
    amps = sv[idx]
    fig = go.Figure(go.Bar(
        x=labels, y=np.abs(amps) ** 2,
        marker=dict(color=np.angle(amps), colorscale="Twilight", cmin=-math.pi, cmax=math.pi, colorbar=dict(title="faz arg(c) [rad]")),
        customdata=np.column_stack([amps.real, amps.imag, np.abs(amps), np.degrees(np.angle(amps))]),
        hovertemplate="|%{x}⟩<br>c = %{customdata[0]:.4f} %{customdata[1]:+.4f}i<br>|c| = %{customdata[2]:.4f}, "
        "arg = %{customdata[3]:.1f}°<br>|c|² = %{y:.4f}<extra></extra>",
    ))
    _layout(fig, title)
    fig.update_layout(hovermode="closest")
    fig.update_xaxes(type="category", title="hesaplama bazı |b⟩", tickangle=-45 if len(labels) > 8 else 0)
    fig.update_yaxes(title="|c_b|²", rangemode="tozero")
    return fig


def correlation_heatmap(rows: list[dict], title: str = "") -> go.Figure:
    n = len(rows)
    z = np.array([[r[f"q{j}"] for j in range(n)] for r in rows])
    labels = [f"q{i}" for i in range(n)]
    fig = go.Figure(go.Heatmap(z=z, x=labels, y=labels, colorscale=DIVERGING, zmin=-1, zmax=1, text=np.round(z, 2),
                               texttemplate="%{text}" if n <= 6 else None, hovertemplate="%{y}, %{x}: %{z:.3f}<extra></extra>"))
    fig.update_layout(title=dict(text=title, x=0), height=320, margin=dict(l=40, r=20, t=40, b=40))
    fig.update_yaxes(autorange="reversed")
    return fig


def circuit_figure(circuit, fold: int = 28, scale: float = 0.7):
    """Matplotlib devre çizimi (Qiskit 'mpl' çizici)."""
    import matplotlib

    matplotlib.use("Agg")
    return circuit.draw(output="mpl", fold=fold, scale=scale, style="clifford")


def circuit_text(circuit, fold: int = 120) -> str:
    return str(circuit.draw(output="text", fold=fold))
