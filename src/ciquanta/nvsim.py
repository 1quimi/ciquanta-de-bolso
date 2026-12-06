"""
Simulador do registrador de 2 qubits de um centro NV em diamante:
spin eletrônico (qubit 0) + spin nuclear do 14N (qubit 1).

Unidades: frequência em MHz, tempo em µs (2π·f·t é adimensional).

Níveis (6): (ms, mI) com ms ∈ {0, -1} e mI ∈ {+1, 0, -1}.
    Qubit eletrônico: |0> = ms 0,  |1> = ms -1
    Qubit nuclear:    |0> = mI +1, |1> = mI 0   (mI -1 = nível de fuga)

A evolução é feita no referencial de laboratório (fases exatas); cada pulso é
resolvido no referencial girante do seu portador, com aproximação de onda
girante (RWA). Isso mantém corretas as fases entre portadores diferentes
(micro-ondas para o elétron, RF para o núcleo).
"""
from __future__ import annotations

import numpy as np
from scipy.linalg import expm

# --- Constantes físicas (valores padrão da literatura) ---
D0 = 2870.0          # MHz, desdobramento de campo zero do estado fundamental
dD_dT = -0.0742      # MHz/K, coeficiente térmico de D
GAMMA_E = 28024.95   # MHz/T, razão giromagnética do elétron
GAMMA_N = 3.0766     # MHz/T, 14N
P_Q = -4.945         # MHz, interação de quadrupolo do 14N
A_PAR = -2.162       # MHz, hiperfino paralelo do 14N
B0 = 0.0512          # T, campo perto do ESLAC (polarização nuclear óptica)

MS = (0, -1)
MI = (+1, 0, -1)
LEVELS = [(ms, mi) for ms in MS for mi in MI]
idx = {lv: k for k, lv in enumerate(LEVELS)}
N = len(LEVELS)


def energies(dT: float = 0.0, alpha: float = 0.0, delta_e: float = 0.0,
             B: float = B0) -> np.ndarray:
    """Energias (MHz) dos 6 níveis.

    dT      desvio de temperatura em relação à calibração (K)
    alpha   coeficiente térmico do campo do ímã (1/K); ex.: NdFeB = -0.0012
    delta_e deslocamento estático do elétron (inomogeneidade do ensemble, MHz)
    B       campo nominal (T), alinhado ao eixo do NV
    """
    D = D0 + dD_dT * dT
    Bt = B * (1 + alpha * dT)
    E = np.zeros(N)
    for k, (ms, mi) in enumerate(LEVELS):
        E[k] = (D * ms**2 + GAMMA_E * Bt * ms + P_Q * mi**2
                - GAMMA_N * Bt * mi + A_PAR * ms * mi)
        if ms == -1:
            E[k] += delta_e
    return E


E_NOM = energies()


def f_e(mi: int, E: np.ndarray = E_NOM) -> float:
    """Frequência (MHz) da transição eletrônica ms 0 -> -1 para um dado mI."""
    return float(E[idx[(-1, mi)]] - E[idx[(0, mi)]])


def f_n(ms: int, E: np.ndarray = E_NOM) -> float:
    """Frequência (MHz) da transição nuclear do qubit (mI +1 <-> 0) no manifold ms."""
    return float(E[idx[(ms, 0)]] - E[idx[(ms, +1)]])


class Sim:
    """Evolução de matriz densidade 6x6.

    Exemplo:
        s = Sim(energies())
        rho = initial_rho()
        rho = s.pulse(rho, 'mw', f_e(0), rabi=1.25, dur=0.4, phase=-np.pi/2)
    """

    def __init__(self, E: np.ndarray):
        self.E = np.asarray(E, float)
        self.t = 0.0

    def _free(self, rho, dt):
        ph = np.exp(-2j * np.pi * self.E * dt)
        return (ph[:, None] * rho) * ph.conj()[None, :]

    def idle(self, rho, dt):
        """Evolução livre por dt (µs)."""
        self.t += dt
        return self._free(rho, dt)

    def pulse(self, rho, kind, f_c, rabi, dur, phase=0.0):
        """Aplica um pulso retangular.

        kind  'mw' (elétron, acopla as três linhas mI) ou
              'rf' (nuclear, acopla ±1 <-> 0 nos dois manifolds)
        f_c   frequência do portador (MHz)
        rabi  frequência de Rabi na ressonância (MHz)
        dur   duração (µs)
        phase fase do portador; acoplamento (Ω/2)·e^{iφ}|baixo><alto| + h.c.
              φ = -π/2 -> Ry(+θ);  φ = 0 -> Rx(+θ)
        """
        K = np.zeros(N)
        pairs = []
        if kind == 'mw':
            for mi in MI:
                K[idx[(-1, mi)]] = 1
                pairs.append((idx[(0, mi)], idx[(-1, mi)]))
        elif kind == 'rf':
            for ms in MS:
                K[idx[(ms, 0)]] = 1          # mI = 0 é o nível mais alto do manifold
                pairs.append((idx[(ms, +1)], idx[(ms, 0)]))
                pairs.append((idx[(ms, -1)], idx[(ms, 0)]))
        else:
            raise ValueError("kind deve ser 'mw' ou 'rf'")
        H = np.diag(self.E - f_c * K).astype(complex)
        for lo, hi in pairs:
            H[lo, hi] += 0.5 * rabi * np.exp(1j * phase)
            H[hi, lo] += 0.5 * rabi * np.exp(-1j * phase)
        R0 = np.exp(2j * np.pi * f_c * self.t * K)          # laboratório -> girante
        rho = (R0[:, None] * rho) * R0.conj()[None, :]
        U = expm(-2j * np.pi * H * dur)
        rho = U @ rho @ U.conj().T
        self.t += dur
        R1 = np.exp(2j * np.pi * f_c * self.t * K)
        return (R1.conj()[:, None] * rho) * R1[None, :]     # girante -> laboratório

    @staticmethod
    def vz(rho, phases):
        """Porta Z virtual: fases diagonais aplicadas em software (duração zero)."""
        ph = np.exp(1j * np.asarray(phases))
        return (ph[:, None] * rho) * ph.conj()[None, :]


def initial_rho(pe: float = 1.0, pn: float = 1.0) -> np.ndarray:
    """Estado inicial: polarização eletrônica pe em ms=0 e nuclear pn em mI=+1
    (o restante do núcleo dividido igualmente entre mI=0 e mI=-1)."""
    re = np.array([pe, 1 - pe])
    rn = np.array([pn, (1 - pn) / 2, (1 - pn) / 2])
    return np.diag(np.kron(re, rn)).astype(complex)


def populations(rho) -> dict:
    """Populações por nível, como dicionário {(ms, mI): p}."""
    p = np.real(np.diag(rho))
    return {lv: float(p[idx[lv]]) for lv in LEVELS}


def gauss_nodes(sigma: float, n: int = 15):
    """Nós e pesos de Gauss-Hermite para média sobre dessintonia gaussiana."""
    if sigma <= 0:
        return np.array([0.0]), np.array([1.0])
    x, w = np.polynomial.hermite.hermgauss(n)
    return np.sqrt(2) * sigma * x, w / np.sqrt(np.pi)


def sigma_from_T2s(T2s_us: float) -> float:
    """Desvio padrão (MHz) da distribuição gaussiana de dessintonias que dá
    decaimento de Ramsey exp[-(t/T2*)^2]."""
    return 1.0 / (np.sqrt(2) * np.pi * T2s_us)
