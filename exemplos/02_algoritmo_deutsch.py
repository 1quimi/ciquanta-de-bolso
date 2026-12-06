"""Exemplo 2: algoritmo de Deutsch no registrador NV + 14N, com e sem eco.

O núcleo é a entrada e o elétron é a ancila. Cada oráculo é calibrado (fases e
janela) na temperatura de referência, como faria o compilador do aparelho.

Rode com:  python exemplos/02_algoritmo_deutsch.py   (leva ~20 s)
"""
from ciquanta.experimentos import ORACULOS, calibrar, deutsch_ensemble

T2S = 0.5   # µs: diamante de qualidade modesta

for eco in (False, True):
    print(f"\n{'Com' if eco else 'Sem'} eco, T2* = {T2S} µs")
    for o in ORACULOS:
        params, _ = calibrar(o, eco=eco, T2s=T2S, rapido=True)
        p = deutsch_ensemble(o, params, T2s=T2S, eco=eco)
        tipo = 'balanceada' if o in ('f=x', 'f=¬x') else 'constante'
        print(f'  {o:5s} ({tipo:10s}) -> resposta certa em {100 * p:5.1f} % das medidas')
