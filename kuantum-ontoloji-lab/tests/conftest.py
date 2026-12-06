import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# Qiskit'in Rust uzantıları ana iş parçacığında yüklenmeli (Streamlit AppTest betiği ayrı iş parçacığında koşar).
import qiskit_aer  # noqa: E402,F401
import qlab.backends  # noqa: E402,F401
import qlab.experiments  # noqa: E402,F401

from qlab.backends import AerSimulatorBackend  # noqa: E402
from qlab.config import NoiseSpec  # noqa: E402


@pytest.fixture(scope="session")
def ideal():
    return AerSimulatorBackend(NoiseSpec())


@pytest.fixture(scope="session")
def noisy():
    return AerSimulatorBackend(NoiseSpec("depolarizing", 0.03))
