"""Exemplo 1: fidelidade da CNOT seletiva em função da deriva térmica, por ímã.

Rode com:  python exemplos/01_cnot_e_deriva.py
"""
from ciquanta.experimentos import IMAS, deriva_linha, fidelidade_cnot

print(f"{'Ímã':12s} {'deriva (kHz/K)':>15s}   fidelidade da CNOT com ΔT = 0; 0,1; 0,5 K")
for nome, alpha in IMAS.items():
    fids = [fidelidade_cnot(dT, alpha, T2s=5.0) for dT in (0.0, 0.1, 0.5)]
    texto = '  '.join(f'{100 * f:6.2f} %' for f in fids)
    print(f'{nome:12s} {deriva_linha(alpha):15.1f}   {texto}')
