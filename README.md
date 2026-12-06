# Ciquanta de Bolso

**Projeto aberto de um computador quântico portátil de 2 qubits que funciona em temperatura ambiente, com um diamante no lugar do criostato.**

[![testes](https://github.com/1quimi/ciquanta-de-bolso/actions/workflows/testes.yml/badge.svg)](https://github.com/1quimi/ciquanta-de-bolso/actions/workflows/testes.yml)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-green)

O projeto nasceu da chegada dos primeiros computadores quânticos da América Latina ao Ciquanta, em João Pessoa (PB). São máquinas supercondutoras de 20 e 100 qubits, com o chip a menos de 10 mK dentro de um criostato de diluição. A pergunta aqui é outra: **dá para fazer um computador quântico que caiba numa mochila?**

A resposta deste projeto: sim, com 2 qubits, usando um **centro NV em diamante**:

- **Qubit 0:** spin do elétron do centro NV, controlado por micro-ondas (~1,435 GHz).
- **Qubit 1:** spin do núcleo de nitrogênio-14 vizinho, controlado por RF (2,9 e 5,1 MHz).
- **Inicialização e leitura:** luz verde (520 nm) e fluorescência vermelha.
- **Hardware:** caixa de ~20 × 40 × 15 cm, menos de 30 W, alimentada por power bank USB-C.

Este repositório traz o **gêmeo digital** do aparelho, um simulador físico em Python, e o **projeto de hardware** completo.

> **Não é um computador para o dia a dia.** Ele não roda jogos nem substitui a CPU. Serve para ensino, demonstração de algoritmos quânticos reais, geração de números aleatórios quânticos e como magnetômetro.

## Resultados do simulador

O modelo tem 6 níveis (elétron ms ∈ {0, −1} × núcleo mI ∈ {+1, 0, −1}) e leva em conta o ensemble de NVs com dispersão T2*. As simulações deram três resultados que orientam o projeto.

### 1. O ímã precisa ser "casado" ao diamante

Num aparelho portátil, quem mais tira o qubit da frequência é o **ímã**, não o diamante. Um NdFeB comum desloca a linha do qubit em **+1,65 MHz/K**, 22 vezes mais que o próprio diamante (−74 kHz/K). As duas derivas têm sinais opostos. Por isso existe um coeficiente térmico de ímã que zera a soma:

```
α* = (dD/dT) / (γe·B) ≈ −0,0052 %/K
```

Esse valor se obtém empilhando **~12 % de SmCo comum + ~88 % de SmCo compensado com gadolínio** (fração medida em fluxo).

![Acerto vs deriva de temperatura](figuras/acerto_vs_deriva.png)

### 2. Um eco em volta do oráculo dispensa diamante caro

Basta pôr dois pulsos π não seletivos em volta do oráculo. Com um diamante barato (T2* = 0,3 µs), o acerto do algoritmo de Deutsch sobe de **80 % para 94 %**.

![Acerto vs T2*](figuras/acerto_vs_t2.png)

### 3. O erro que sobra é a polarização nuclear

Com ímã casado e eco, o acerto cai quase na mesma proporção da polarização do ¹⁴N: **98,5 % → 89 % → 79 %** para polarização de 100 %, 90 % e 80 %. Em ensembles, a literatura relata cerca de 80 %.

Todos os números estão em [`resultados/resultados.json`](resultados/resultados.json) e podem ser reproduzidos com um comando (veja abaixo).

## Como usar

### Instalação

Requer Python 3.9 ou mais novo. Para só usar o simulador:

```bash
pip install "ciquanta-de-bolso[graficos] @ git+https://github.com/1quimi/ciquanta-de-bolso"
```

Para mexer no código:

```bash
git clone https://github.com/1quimi/ciquanta-de-bolso.git
cd ciquanta-de-bolso
pip install -e ".[graficos]"
```

### Linha de comando

```bash
ciquanta frequencias                     # frequências dos qubits a 51,2 mT
ciquanta deriva                          # deriva térmica por ímã e o ímã casado
ciquanta cnot --ima NdFeB --dT 0.1       # fidelidade da CNOT com 0,1 K de deriva
ciquanta leitura                         # disparos e tempo por resultado na leitura óptica
ciquanta reproduzir --rapido --graficos  # todos os experimentos em ~30 s
ciquanta reproduzir --graficos           # versão completa (~3 min), gera resultados/ e figuras/
```

Também funciona como `python -m ciquanta ...`.

### Como biblioteca

```python
import numpy as np
from ciquanta import Sim, energies, f_e, populations
from ciquanta.nvsim import idx
from ciquanta.experimentos import OM_SEL, T_SEL

# Estado inicial: elétron em ms=0 (|0>), núcleo em mI=0 (|1>)
rho = np.zeros((6, 6), complex)
rho[idx[(0, 0)], idx[(0, 0)]] = 1

# CNOT (π seletivo na linha mI=0) com 0,2 K de deriva e ímã de NdFeB
s = Sim(energies(dT=0.2, alpha=-0.0012))
rho = s.pulse(rho, 'mw', f_e(0), OM_SEL, T_SEL, -np.pi / 2)
print(populations(rho))   # o ideal seria 100 % em (ms=-1, mI=0)
```

Mais exemplos em [`exemplos/`](exemplos/).

### Testes

```bash
pip install -e ".[dev]"
pytest
```

## Projeto de hardware

- [`docs/PROJETO.md`](docs/PROJETO.md): por que NV e não supercondutor ou RMN, arquitetura, portas e frequências, orçamento de leitura e energia.
- [`docs/HARDWARE.md`](docs/HARDWARE.md): lista de materiais com custo estimado (R$ 6,5 mil a R$ 20 mil), roteiro de construção em 6 fases e segurança.

```
Host (Raspberry Pi) ─► FPGA ─┬─► Laser 520 nm ──────┐
        ▲                    ├─► Micro-ondas 1,435 GHz ├─► Diamante NV + ímã casado 51,2 mT + TEC
        │                    └─► RF nuclear 2,9/5,1 MHz ┘              │
        └──────────── Fotodiodo + TIA + ADC ◄── fluorescência ─────────┘
```

## Limites do modelo

Os resultados vêm de simulação e precisam ser confirmados na bancada. O modelo:

- põe ímã e diamante na mesma temperatura (um gradiente de ~2 K já consome a margem da CNOT);
- trata como zero os coeficientes térmicos do quadrupolo e do hiperfino do ¹⁴N;
- usa dispersão T2* gaussiana estática, sem T1, sem despolarização por laser e sem as outras três orientações de NV;
- dá populações exatas na leitura (o custo da leitura óptica está em `ciquanta leitura`);
- calibra as fases de cada porta na temperatura de referência, como faria o compilador do aparelho.

Também não houve busca exaustiva para saber se a compensação ímã–diamante já foi publicada para magnetômetros NV. Se você conhece uma referência, abra uma *issue*.

## Como contribuir

Contribuições são bem-vindas: medidas reais de bancada, firmware do sequenciador (VHDL/Verilog), PCB das antenas, tradução e melhorias no modelo. Veja [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Licença

- Código: [MIT](LICENSE).
- Documentação (`docs/`) e figuras: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.pt_BR).

## Referências principais

- Ciquanta: [A União](https://auniao.pb.gov.br/noticias/ultimas/computadores-quanticos-chegam-a-pb) e [Convergência Digital](https://convergenciadigital.com.br/?p=56727)
- Montagem NV de baixo custo: [Stegemann et al., Eur. J. Phys. 44, 035402 (2023)](https://inspirehep.net/files/417ac4fd9c69c532f3d1ed8b6b38c5f0)
- Aparelho portátil com Arduino para ressonância pulsada em NV: [AIP Advances (2022)](https://doaj.org/article/2dd9f812b0c64158a0bcca882332c86f)
- Polarização nuclear no ESLAC: [Jacques et al. (2009)](https://web3.arxiv.org/pdf/0808.0154), [Fischer et al.](https://arxiv.org/pdf/1202.1072) e [Busaite et al.](https://arxiv.org/pdf/2009.10516)
- SmCo compensado com Gd: [arXiv:1912.04840](https://arxiv.org/pdf/1912.04840)

---

*English summary:* Open design and physics simulator for a portable, room-temperature 2-qubit quantum computer based on a diamond NV center (electron spin + ¹⁴N nuclear spin). Simulations identify the permanent magnet's thermal drift as the dominant error and propose a temperature-matched SmCo/SmCo-Gd stack (α* ≈ −0.0052 %/K) that cancels it, plus an echo-protected oracle that tolerates low-cost diamond. Run `pip install -e ".[graficos]" && ciquanta reproduzir --rapido --graficos`.
