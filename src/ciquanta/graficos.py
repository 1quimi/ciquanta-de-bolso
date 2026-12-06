"""Gera as figuras do README a partir de um arquivo de resultados (JSON)."""
from __future__ import annotations

import json
from pathlib import Path

AZUL = '#2a6fdb'
CINZA = '#9a9a92'


def _plt():
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
    except ImportError as e:  # pragma: no cover
        raise SystemExit('Instale os extras de gráficos: pip install "ciquanta-de-bolso[graficos]"') from e
    plt.rcParams.update({'font.size': 11, 'axes.spines.top': False,
                         'axes.spines.right': False})
    return plt


def figura_deriva(res: dict, destino: Path) -> Path:
    plt = _plt()
    d = res['deutsch_vs_dT']
    deriva = res['deriva']['deriva_kHz_por_K']
    fig, ax = plt.subplots(figsize=(8, 4.6))
    for nome, ys in d['curvas'].items():
        destaque = nome == 'Ímã casado'
        ax.plot(d['dT'], [100 * y for y in ys], '-o', ms=4,
                color=AZUL if destaque else CINZA, lw=3 if destaque else 1.8,
                label=f'{nome} · {deriva[nome]:,.0f} kHz/K'.replace(',', '.'))
    ax.axhline(95, ls='--', color='#666', lw=1)
    ax.text(1.0, 92.0, 'critério de 95 %', ha='center', color='#555')
    ax.set_ylim(50, 101)
    ax.set_xlabel('Deriva de temperatura desde a calibração (K)')
    ax.set_ylabel('Acerto do algoritmo de Deutsch (%)')
    ax.set_title('NdFeB perde acerto com 0,4 K de deriva; o ímã casado fica estável', loc='left')
    ax.legend(frameon=False, loc='lower left')
    fig.tight_layout()
    caminho = destino / 'acerto_vs_deriva.png'
    fig.savefig(caminho, dpi=150)
    plt.close(fig)
    return caminho


def figura_eco(res: dict, destino: Path) -> Path:
    plt = _plt()
    d = res['deutsch_vs_T2s']
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.plot(d['T2s_us'], [100 * y for y in d['sem eco']], '-o', color=CINZA, lw=1.8, label='Sem eco')
    ax.plot(d['T2s_us'], [100 * y for y in d['com eco']], '-o', color=AZUL, lw=3, label='Com eco')
    ax.axhline(95, ls='--', color='#666', lw=1)
    ax.set_xscale('log')
    ax.minorticks_off()
    ax.set_xticks(d['T2s_us'])
    ax.set_xticklabels([f'{t:g}'.replace('.', ',') for t in d['T2s_us']])
    ax.set_ylim(75, 101)
    ax.set_xlabel('T2* do diamante (µs, escala log)')
    ax.set_ylabel('Acerto do algoritmo de Deutsch (%)')
    ax.set_title('O eco permite usar um diamante barato', loc='left')
    ax.legend(frameon=False, loc='lower right')
    fig.tight_layout()
    caminho = destino / 'acerto_vs_t2.png'
    fig.savefig(caminho, dpi=150)
    plt.close(fig)
    return caminho


def gerar(arquivo_json: str | Path, destino: str | Path = 'figuras') -> list[Path]:
    res = json.loads(Path(arquivo_json).read_text(encoding='utf-8'))
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    return [figura_deriva(res, destino), figura_eco(res, destino)]
