"""Linha de comando: `ciquanta <comando>`."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .experimentos import (IMAS, deriva_termica, fidelidade_cnot,
                           orcamento_leitura, reproduzir)
from .nvsim import MI, f_e, f_n


def cmd_frequencias(_args):
    print('Linhas do elétron (ms 0 -> -1), campo de 51,2 mT:')
    for mi in MI:
        print(f'  mI = {mi:+d}: {f_e(mi):10.3f} MHz')
    print('Qubit nuclear (mI +1 <-> 0):')
    print(f'  elétron em ms =  0: {f_n(0):.3f} MHz')
    print(f'  elétron em ms = -1: {f_n(-1):.3f} MHz')


def cmd_deriva(_args):
    d = deriva_termica()
    print(f'Só o diamante: {d["deriva_so_diamante_kHz_por_K"]:.1f} kHz/K')
    for nome, v in d['deriva_kHz_por_K'].items():
        print(f'  {nome:12s} {v:10.1f} kHz/K')
    print(f'Coeficiente que cancela a deriva: α* = {d["alpha_estrela_pct_por_K"]:.4f} %/K')
    print(f'Ímã empilhado: {100 * d["fracao_smco_comum"]:.1f} % do fluxo de SmCo comum '
          f'+ {100 * (1 - d["fracao_smco_comum"]):.1f} % de SmCo-Gd')


def cmd_cnot(args):
    a = IMAS[args.ima]
    F = fidelidade_cnot(args.dT, a, args.t2)
    print(f'CNOT seletiva, ímã {args.ima}, ΔT = {args.dT} K, T2* = {args.t2} µs: '
          f'fidelidade = {100 * F:.2f} %')


def cmd_leitura(_args):
    for nome, v in orcamento_leitura().items():
        print(f'{nome:30s} {v["disparos"]:10.0f} disparos  '
              f'{1e3 * v["segundos_por_resultado"]:10.1f} ms por resultado')


def cmd_reproduzir(args):
    res = reproduzir(rapido=args.rapido, log=lambda m: print(m, file=sys.stderr))
    saida = Path(args.saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float),
                     encoding='utf-8')
    print(f'Resultados salvos em {saida}')
    if args.graficos:
        from .graficos import gerar
        for p in gerar(saida, args.figuras):
            print(f'Figura: {p}')


def cmd_graficos(args):
    from .graficos import gerar
    for p in gerar(args.json, args.figuras):
        print(f'Figura: {p}')


def main(argv=None):
    p = argparse.ArgumentParser(prog='ciquanta',
                                description='Simulador do Ciquanta de Bolso (NV + 14N).')
    p.add_argument('--versao', action='version', version=f'ciquanta {__version__}')
    sub = p.add_subparsers(dest='comando', required=True)

    sub.add_parser('frequencias', help='frequências dos qubits a 51,2 mT').set_defaults(f=cmd_frequencias)
    sub.add_parser('deriva', help='deriva térmica por ímã e o ímã casado').set_defaults(f=cmd_deriva)
    sub.add_parser('leitura', help='orçamento de leitura óptica').set_defaults(f=cmd_leitura)

    c = sub.add_parser('cnot', help='fidelidade da CNOT seletiva')
    c.add_argument('--ima', choices=list(IMAS), default='Ímã casado')
    c.add_argument('--dT', type=float, default=0.0, help='deriva de temperatura (K)')
    c.add_argument('--t2', type=float, default=5.0, help='T2* do diamante (µs)')
    c.set_defaults(f=cmd_cnot)

    r = sub.add_parser('reproduzir', help='roda todos os experimentos')
    r.add_argument('--rapido', action='store_true', help='grades menores (~1–2 min)')
    r.add_argument('--saida', default='resultados/resultados.json')
    r.add_argument('--graficos', action='store_true', help='gera as figuras ao final')
    r.add_argument('--figuras', default='figuras')
    r.set_defaults(f=cmd_reproduzir)

    g = sub.add_parser('graficos', help='gera figuras a partir de um JSON de resultados')
    g.add_argument('json')
    g.add_argument('--figuras', default='figuras')
    g.set_defaults(f=cmd_graficos)

    args = p.parse_args(argv)
    args.f(args)


if __name__ == '__main__':
    main()
