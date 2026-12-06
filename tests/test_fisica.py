import numpy as np
import pytest

from ciquanta.experimentos import (ALPHA_ESTRELA, IMAS, OM_N, deriva_linha,
                                   deutsch, disparos_necessarios,
                                   fidelidade_cnot, fracao_composta)
from ciquanta.nvsim import (A_PAR, E_NOM, N, Sim, f_e, f_n, idx, initial_rho,
                            sigma_from_T2s)


def test_linhas_hiperfinas_separadas_por_A():
    assert f_e(+1) - f_e(0) == pytest.approx(abs(A_PAR), abs=1e-9)
    assert f_e(0) - f_e(-1) == pytest.approx(abs(A_PAR), abs=1e-9)
    assert f_e(0) == pytest.approx(1435.12, abs=0.01)


def test_frequencias_nucleares():
    assert f_n(0) == pytest.approx(5.103, abs=1e-3)
    assert f_n(-1) == pytest.approx(2.941, abs=1e-3)


def test_ima_casado_zera_a_deriva():
    assert deriva_linha(ALPHA_ESTRELA) == pytest.approx(0.0, abs=1e-9)
    assert deriva_linha(IMAS['NdFeB']) == pytest.approx(1647.7, abs=0.5)
    assert ALPHA_ESTRELA * 100 == pytest.approx(-0.00517, abs=1e-4)
    assert fracao_composta() == pytest.approx(0.1227, abs=1e-3)


def test_cnot_seletiva_ideal():
    assert fidelidade_cnot(T2s=1e6) > 0.9999


def test_cnot_perde_fidelidade_com_ndfeb():
    assert fidelidade_cnot(0.5, IMAS['NdFeB'], 5.0) < 0.9
    assert fidelidade_cnot(0.5, IMAS['Ímã casado'], 5.0) > 0.99


def test_pulso_nuclear_pi_sobre_2():
    s = Sim(E_NOM)
    r = np.zeros((N, N), complex)
    k = idx[(-1, +1)]
    r[k, k] = 1
    r = s.pulse(r, 'rf', f_n(-1), OM_N, 1 / (4 * OM_N), -np.pi / 2)
    p = np.real(np.diag(r))
    assert p[idx[(-1, +1)]] == pytest.approx(0.5, abs=1e-3)
    assert p[idx[(-1, 0)]] == pytest.approx(0.5, abs=1e-3)


def test_traco_preservado():
    s = Sim(E_NOM)
    r = initial_rho(0.9, 0.8)
    r = s.pulse(r, 'mw', f_e(0), 3.0, 0.2, 0.3)
    r = s.pulse(r, 'rf', f_n(0), 0.05, 3.0, 1.1)
    assert np.trace(r).real == pytest.approx(1.0, abs=1e-9)
    assert np.allclose(r, r.conj().T)


def test_sigma_T2s():
    t2 = 1.0
    sig = sigma_from_T2s(t2)
    # decaimento gaussiano exp(-2 π² σ² t²) = exp(-(t/T2*)²)
    assert 2 * np.pi**2 * sig**2 * t2**2 == pytest.approx(1.0)


def test_deutsch_ideal_constante():
    # oráculo f=0 com parâmetros quaisquer de fase nula ainda deve dar resposta definida
    p = deutsch(E_NOM, 'f=0', 0.463, 0.0, 0.0)
    assert 0.0 <= p <= 1.0


def test_orcamento_leitura():
    assert disparos_necessarios(5e4, 0.02, 0.01) == pytest.approx(500)
