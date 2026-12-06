"""
Experimentos numéricos do Ciquanta de Bolso.

    deriva_termica()       deriva da linha do qubit por tipo de ímã e o ímã "casado"
    fidelidade_cnot()      fidelidade da CNOT seletiva (tabela-verdade)
    deutsch() / calibrar() algoritmo de Deutsch (núcleo = entrada, elétron = ancila)
    orcamento_leitura()    disparos e tempo por resultado na leitura óptica
    reproduzir()           roda tudo e devolve um dicionário de resultados
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import minimize

from .nvsim import (A_PAR, B0, GAMMA_E, N, Sim, dD_dT, energies, f_e, f_n,
                    gauss_nodes, idx, initial_rho, sigma_from_T2s)

# ---------------------------------------------------------------------------
# Ímãs
# ---------------------------------------------------------------------------
GB = GAMMA_E * B0                       # MHz
ALPHA_ESTRELA = dD_dT / GB              # 1/K, cancela df/dT da linha ms 0 -> -1

IMAS = {
    'NdFeB': -0.0012,
    'SmCo comum': -0.00035,
    'SmCo-Gd': -0.00001,
    'Ímã casado': ALPHA_ESTRELA,
}


def deriva_linha(alpha: float) -> float:
    """df/dT (kHz/K) da linha ms 0 -> -1:  f = D - γB  ->  dD/dT - γ·B·α."""
    return (dD_dT - GB * alpha) * 1e3


def fracao_composta(a_comum: float = -0.00035, a_gd: float = -0.00001,
                    alvo: float = ALPHA_ESTRELA) -> float:
    """Fração do fluxo vinda do SmCo comum para que o ímã empilhado tenha α = alvo."""
    return (alvo - a_gd) / (a_comum - a_gd)


def deriva_termica() -> dict:
    return {
        'deriva_kHz_por_K': {k: deriva_linha(a) for k, a in IMAS.items()},
        'deriva_so_diamante_kHz_por_K': dD_dT * 1e3,
        'alpha_estrela_pct_por_K': ALPHA_ESTRELA * 100,
        'fracao_smco_comum': fracao_composta(),
    }


# ---------------------------------------------------------------------------
# CNOT seletiva
# ---------------------------------------------------------------------------
OM_SEL = abs(A_PAR) / np.sqrt(3)     # linha vizinha completa uma volta de 2π
T_SEL = 1 / (2 * OM_SEL)


def fidelidade_cnot(dT: float = 0.0, alpha: float = 0.0, T2s: float = 5.0,
                    linha: int = 0, deteccao: float = 0.0) -> float:
    """Média, sobre as 4 entradas da base, da probabilidade de saída correta da
    CNOT (núcleo controla elétron) feita com um π seletivo na linha mI=`linha`.
    As frequências ficam calibradas em dT = 0; `deteccao` soma uma dessintonia
    fixa (MHz) ao elétron."""
    xs, ws = gauss_nodes(sigma_from_T2s(T2s))
    fc = f_e(linha)
    F = 0.0
    for x, w in zip(xs, ws):
        E = energies(dT, alpha, x + deteccao)
        for e_in in (0, -1):
            for mi in (+1, 0):
                r = np.zeros((N, N), complex)
                k = idx[(e_in, mi)]
                r[k, k] = 1
                r = Sim(E).pulse(r, 'mw', fc, OM_SEL, T_SEL, -np.pi / 2)
                e_out = (-1 if e_in == 0 else 0) if mi == linha else e_in
                F += w * np.real(r[idx[(e_out, mi)], idx[(e_out, mi)]]) / 4
    return float(F)


# ---------------------------------------------------------------------------
# Algoritmo de Deutsch
# ---------------------------------------------------------------------------
OM_H = 10.0          # MHz, pulsos duros (não seletivos) no elétron
OM_N = 0.025         # MHz, Rabi nuclear
F_MID = 0.5 * (f_e(+1) + f_e(0))
ORACULOS = ('f=0', 'f=1', 'f=x', 'f=¬x')
BALANCEADO = {'f=0': False, 'f=1': False, 'f=x': True, 'f=¬x': True}


def deutsch(E, oraculo, W, phi2, theta, om_h=OM_H, pn=1.0, eco=False) -> float:
    """Probabilidade de resposta certa ("constante" -> núcleo em |0>,
    "balanceada" -> núcleo em |1>) para um ponto do ensemble com energias E.

    W      duração da janela do oráculo (µs)
    phi2   fase do segundo π/2 do elétron (calibrada)
    theta  fase da porta Z virtual nuclear (calibrada)
    eco    insere π_x antes e depois do oráculo (CPMG-2)
    """
    s = Sim(E)
    r = initial_rho(1.0, pn)
    th = 1 / (2 * om_h)
    r = s.pulse(r, 'mw', F_MID, om_h, th, -np.pi / 2)                     # ancila -> |1>
    r = s.pulse(r, 'rf', f_n(-1), OM_N, 1 / (4 * OM_N), -np.pi / 2)       # entrada -> |+>
    r = s.pulse(r, 'mw', F_MID, om_h, th / 2, -np.pi / 2)                 # ancila -> |->

    def nucleo(r, Wc):
        if oraculo == 'f=0':
            return s.idle(r, Wc)
        if oraculo == 'f=1':
            r = s.idle(r, (Wc - th) / 2)
            r = s.pulse(r, 'mw', F_MID, om_h, th, 0.0)
            return s.idle(r, (Wc - th) / 2)
        linha = 0 if oraculo == 'f=x' else +1
        r = s.idle(r, (Wc - T_SEL) / 2)
        r = s.pulse(r, 'mw', f_e(linha), OM_SEL, T_SEL, 0.0)
        return s.idle(r, (Wc - T_SEL) / 2)

    if not eco:
        r = nucleo(r, W)
    else:   # τ/2 – π_x – [oráculo em τ] – π_x – τ/2 ;  X·Sel_x·X = Sel_x
        tau = W / 2
        r = s.idle(r, tau / 2)
        r = s.pulse(r, 'mw', F_MID, om_h, th, 0.0)
        r = nucleo(r, tau)
        r = s.pulse(r, 'mw', F_MID, om_h, th, 0.0)
        r = s.idle(r, tau / 2)
    r = s.pulse(r, 'mw', F_MID, om_h, th / 2, phi2)                       # ancila de volta
    ph = np.zeros(N)
    for ms in (0, -1):
        ph[idx[(ms, 0)]] = theta
    r = Sim.vz(r, ph)
    r = s.pulse(r, 'rf', f_n(-1), OM_N, 1 / (4 * OM_N), np.pi / 2)        # π/2 final
    pop = np.real(np.diag(r))
    p1 = pop[idx[(0, 0)]] + pop[idx[(-1, 0)]]
    p0 = pop[idx[(0, +1)]] + pop[idx[(-1, +1)]]
    return float(p1 if BALANCEADO[oraculo] else p0)


def deutsch_ensemble(oraculo, params, dT=0.0, alpha=0.0, T2s=1.0, pn=1.0,
                     om_h=OM_H, eco=False, nos=11) -> float:
    xs, ws = gauss_nodes(sigma_from_T2s(T2s), nos)
    return float(sum(w * deutsch(energies(dT, alpha, x), oraculo, *params,
                                 om_h=om_h, pn=pn, eco=eco)
                     for x, w in zip(xs, ws)))


def calibrar(oraculo, om_h=OM_H, eco=False, T2s=1.0, rapido=False):
    """Calibração por porta na temperatura de referência, no próprio ensemble:
    escolhe a janela W e as fases (phi2, theta). Devolve (params, acerto)."""
    nos = 5 if rapido else 7
    passos = 6 if rapido else 8

    def f(v):
        return deutsch_ensemble(oraculo, v, T2s=T2s, om_h=om_h, eco=eco, nos=nos)

    Wmin = (T_SEL + 0.02) * (2 if eco else 1) + (2 / om_h if eco else 0)
    melhor = (-1.0, None)
    for W in np.arange(Wmin, Wmin + 0.9, 0.08 if rapido else 0.04):
        for phi2 in np.linspace(-np.pi, np.pi, passos, endpoint=False):
            for theta in np.linspace(-np.pi, np.pi, passos, endpoint=False):
                p = f((W, phi2, theta))
                if p > melhor[0]:
                    melhor = (p, (W, phi2, theta))
    res = minimize(lambda v: -f(v) if v[0] >= Wmin else 1.0, melhor[1],
                   method='Nelder-Mead',
                   options={'xatol': 1e-4, 'fatol': 1e-6,
                            'maxiter': 150 if rapido else 400})
    return tuple(float(v) for v in res.x), float(-res.fun)


def calibrar_todos(**kw) -> dict:
    return {o: calibrar(o, **kw)[0] for o in ORACULOS}


def acerto_medio(cal, **kw) -> float:
    return float(np.mean([deutsch_ensemble(o, cal[o], **kw) for o in ORACULOS]))


# ---------------------------------------------------------------------------
# Leitura óptica
# ---------------------------------------------------------------------------
CENARIOS_LEITURA = (
    ('LED + fotodiodo', 2e3, 0.01),
    ('Laser 100 mW + fotodiodo', 5e4, 0.02),
    ('Laser + concentrador de luz', 2e5, 0.03),
)


def disparos_necessarios(fotons: float, contraste: float, sigma: float = 0.01) -> float:
    """M = 1 / (C² · N · σ²): disparos para erro padrão σ na população."""
    return 1.0 / (contraste**2 * fotons * sigma**2)


def orcamento_leitura(t_disparo_us: float = 50.0, sigma: float = 0.01) -> dict:
    out = {}
    for nome, nph, C in CENARIOS_LEITURA:
        M = disparos_necessarios(nph, C, sigma)
        out[nome] = {'fotons_por_disparo': nph, 'contraste': C,
                     'disparos': M, 'segundos_por_resultado': M * t_disparo_us * 1e-6}
    return out


# ---------------------------------------------------------------------------
# Tudo
# ---------------------------------------------------------------------------
def reproduzir(rapido: bool = False, log=print) -> dict:
    """Roda todos os experimentos. rapido=True usa grades menores (~1 min)."""
    out = {'deriva': deriva_termica()}

    log('CNOT seletiva vs deriva térmica...')
    dTs = np.linspace(0, 2.0, 6 if rapido else 21)
    out['cnot'] = {'dT': dTs.tolist(), 'curvas': {
        f'{nome} | T2*={T2s:g} µs': [fidelidade_cnot(d, a, T2s) for d in dTs]
        for T2s in (1.0, 5.0) for nome, a in IMAS.items()}}

    log('Deutsch vs T2* (sem e com eco)...')
    T2_grid = [0.3, 1.0, 5.0] if rapido else [0.3, 0.5, 1.0, 2.0, 5.0]
    d = {'T2s_us': T2_grid, 'sem eco': [], 'com eco': []}
    cal1 = None
    for t in T2_grid:
        c0 = calibrar_todos(T2s=t, rapido=rapido)
        c1 = calibrar_todos(T2s=t, eco=True, rapido=rapido)
        if t == 1.0:
            cal1 = c1
        d['sem eco'].append(acerto_medio(c0, T2s=t))
        d['com eco'].append(acerto_medio(c1, T2s=t, eco=True))
        log(f'  T2* = {t} µs: sem eco {d["sem eco"][-1]:.3f}, com eco {d["com eco"][-1]:.3f}')
    out['deutsch_vs_T2s'] = d

    log('Deutsch vs deriva térmica por ímã (com eco, T2* = 1 µs)...')
    dT2 = np.linspace(0, 2.0, 5 if rapido else 11)
    out['deutsch_vs_dT'] = {'dT': dT2.tolist(), 'curvas': {
        k: [acerto_medio(cal1, dT=x, alpha=a, T2s=1.0, eco=True) for x in dT2]
        for k, a in IMAS.items()}}

    log('Deutsch vs polarização nuclear...')
    out['deutsch_vs_pn'] = {pn: acerto_medio(cal1, T2s=1.0, eco=True, pn=pn)
                            for pn in (1.0, 0.9, 0.8)}

    if not rapido:
        log('Deutsch vs Rabi dos pulsos duros...')
        om_grid = [3.0, 5.0, 7.5, 10.0, 15.0, 20.0]
        out['deutsch_vs_rabi'] = {'rabi_MHz': om_grid, 'acerto': [
            acerto_medio(calibrar_todos(om_h=om, eco=True, T2s=1.0),
                         T2s=1.0, om_h=om, eco=True) for om in om_grid]}

    out['leitura'] = orcamento_leitura()
    return out
