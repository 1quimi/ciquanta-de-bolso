# Ciquanta de Bolso: projeto

## Por que um computador quântico portátil precisa de outro qubit

Os computadores do Ciquanta (João Pessoa, PB) são supercondutores: duas máquinas, de 20 e de 100 qubits, fabricadas pela CETC-IQC, com custo de cerca de R$ 80 milhões ([Convergência Digital](https://convergenciadigital.com.br/?p=56727)). O chip opera abaixo de 10 mK, dentro de um criostato de diluição: é o "lustre" dourado que aparece nos vídeos. A máquina depende do criostato, de compressor, de rack de eletrônica e de uma sala com blindagem eletromagnética.

Para caber numa mochila, o qubit precisa funcionar em temperatura ambiente.

## Escolha da plataforma

| Plataforma | Temperatura | Qubits | Tamanho e energia | Portátil? |
| --- | --- | --- | --- | --- |
| Supercondutor (Ciquanta) | < 10 mK | 20 e 100 | Sala blindada, criostato e rack | Não |
| RMN de mesa ([SpinQ Gemini Mini](https://pc.watch.impress.co.jp/docs/news/1463929.html)) | Ambiente | 2 | 14 kg, ~60 W | Sim, mas pesado |
| NV comercial ([Quantum Brilliance QDK](https://www.olcf.ornl.gov/2025/09/02/qa-inside-quantum-brilliances-quantum-computer-technology/)) | Ambiente | 2 por QPU | Rack com GPU e CPU | Transportável |
| NV didático ([Stegemann et al.](https://inspirehep.net/files/417ac4fd9c69c532f3d1ed8b6b38c5f0)) | Ambiente | 1 (ensemble, ODMR) | Peças impressas em 3D, < € 250 | Sim |
| **Ciquanta de Bolso** | Ambiente | 2 (elétron + ¹⁴N) | Caixa ~20 × 40 × 15 cm, < 30 W | Sim |

A RMN de mesa precisa de um ímã de ~1 T, e o sinal cai rapidamente a cada qubit acrescentado. O NV trabalha com 51 mT, campo que cabe num anel de SmCo pequeno, e tem caminho para mais qubits com os núcleos de carbono-13 vizinhos.

## Arquitetura

```
Host (Raspberry Pi 5) ── compila OpenQASM em pulsos, interface web por Wi-Fi
        │
FPGA sequenciador ── pulsos com resolução de ns, lê o ADC a cada disparo
   ├── Laser 520 nm, 100 mW (TTL) ─────────┐
   ├── Micro-ondas 1,435 GHz (ADF4351, chave, 10 W) ──┤──► Cabeça quântica:
   └── RF nuclear 2,9 e 5,1 MHz (DDS, bobina) ────────┘     diamante NV
                                                             ímã casado 51,2 mT
                                                             TEC + termistores
Fotodiodo + TIA + ADC (filtro 650 nm) ◄── fluorescência ────┘
```

Com 51,2 mT alinhado ao eixo do NV, o qubit eletrônico tem três linhas, uma por estado do núcleo: 1.437,29, 1.435,12 e 1.432,96 MHz (mI = +1, 0, −1). O qubit nuclear usa mI = +1 (|0⟩) e mI = 0 (|1⟩).

| Operação | Como é feita | Parâmetros simulados |
| --- | --- | --- |
| Inicializar | Laser perto de 51 mT (ESLAC) polariza elétron e núcleo | — |
| X ou H no elétron | Pulso duro de micro-ondas centrado entre as linhas mI = +1 e 0 | Ω = 10 MHz; π em 50 ns |
| CNOT (núcleo controla elétron) | π seletivo numa linha hiperfina; a vizinha completa uma volta de 2π | Ω = A/√3 ≈ 1,25 MHz (A = 2,16 MHz); 401 ns |
| Rotação no núcleo | RF na transição mI +1 ↔ 0 | 5,103 MHz (elétron em 0) ou 2,941 MHz (elétron em −1); Ω = 25 kHz; π/2 em 10 µs |
| Z | Virtual: muda a fase dos pulsos seguintes em software | 0 ns |
| Ler | Fluorescência; o núcleo é lido copiando seu estado para o elétron com uma CNOT | ver orçamento |

## Resultado 1: ímã casado ao diamante

A linha do qubit vale f = D − γB. O diamante muda D em −74 kHz/K; um NdFeB (−0,12 %/K) desloca a linha em +1,65 MHz/K. Como as derivas têm sinais opostos na transição ms 0 → −1, o coeficiente

```
α* = (dD/dT) / (γe·B) = −74 kHz/K / 1,435 GHz ≈ −0,0052 %/K
```

zera a soma. Ele fica entre o SmCo comum (−0,035 %/K) e o SmCo-Gd (−0,001 %/K). Empilhando os dois, o coeficiente efetivo é a média ponderada pelo fluxo: ~12 % de SmCo comum e ~88 % de SmCo-Gd. Na transição ms 0 → +1 as derivas se somam, por isso o projeto usa só a −1.

| Ímã | ΔT tolerado pela CNOT (≥ 99 %, T2* = 5 µs) | ΔT tolerado pelo algoritmo com eco (≥ 95 %) |
| --- | --- | --- |
| NdFeB | ~0,09 K | ~0,35 K |
| SmCo comum | ~0,33 K | ~1,4 K |
| SmCo-Gd | ~2,3 K | > 2 K |
| Ímã casado | limitado pelo gradiente ímã–diamante | > 2 K |

## Resultado 2: oráculo protegido por eco

No algoritmo de Deutsch, o elétron fica em superposição durante o oráculo, e num ensemble essa superposição se desfaz em cerca de T2*. Dois pulsos π_x, antes e depois do oráculo, revertem a perda. Como a CNOT seletiva também é uma rotação em x, X · CNOT · X = CNOT. Com T2* = 0,3 µs o acerto vai de 80 % para 94 %. O eco também cancela a fase do hiperfino durante a janela, o que simplifica a calibração.

O Rabi dos pulsos duros entra no acerto: 88 % com 3 MHz, 94 % com 5 MHz, 98,5 % com 10 MHz e 99,4 % com 20 MHz (T2* = 1 µs, com eco).

## Resultado 3: orçamento de erros, leitura e energia

Com ímã casado e eco, o limite passa a ser a polarização do ¹⁴N: o acerto cai de 98,5 % (polarização perfeita) para 89 % (90 %) e 79 % (80 %). Num NV único a polarização passa de 98 % ([Jacques et al.](https://web3.arxiv.org/pdf/0808.0154)); em ensembles o valor relatado é 80 % ([Fischer et al.](https://arxiv.org/pdf/1202.1072)).

Leitura óptica do ensemble, com M = 1 / (C² · N · σ²) disparos para erro padrão σ:

| Cenário (hipóteses) | Fótons por disparo | Contraste | Disparos para ±1 p.p. | Tempo por resultado |
| --- | --- | --- | --- | --- |
| LED + fotodiodo | 2 × 10³ | 1 % | 50.000 | 2,5 s |
| Laser 100 mW + fotodiodo | 5 × 10⁴ | 2 % | 500 | 25 ms |
| Laser + concentrador de luz | 2 × 10⁵ | 3 % | ~56 | 3 ms |

Cada disparo conta 50 µs (repolarização, ~22 µs de circuito e leitura). Fótons e contraste são hipóteses a medir na Fase 1.

| Bloco | Potência elétrica |
| --- | --- |
| Laser 520 nm | 1–2 W |
| Amplificador de micro-ondas | 8–15 W |
| TEC do diamante e do ímã | 3–8 W |
| FPGA, sintetizadores e host | 5–7 W |
| **Total** | **~17–32 W** |

Um power bank USB-C de 100 Wh dá de 3 a 5 horas de operação.

## Fontes

- [A União — Computadores quânticos chegam à PB](https://auniao.pb.gov.br/noticias/ultimas/computadores-quanticos-chegam-a-pb)
- [Convergência Digital — primeiros computadores quânticos da América Latina](https://convergenciadigital.com.br/?p=56727)
- [Movimento Econômico — temperatura do chip](https://movimentoeconomico.com.br/tecnologia/2026/06/26/paraiba-quantica-parceria-com-china-inicia-nova-era-computacional-no-brasil/)
- [PC Watch — SpinQ Gemini Mini](https://pc.watch.impress.co.jp/docs/news/1463929.html)
- [OLCF/ORNL — Quantum Brilliance QDK](https://www.olcf.ornl.gov/2025/09/02/qa-inside-quantum-brilliances-quantum-computer-technology/)
- [Stegemann et al. — montagem NV de baixo custo](https://inspirehep.net/files/417ac4fd9c69c532f3d1ed8b6b38c5f0)
- [Williams et al. — magnetômetro de diamante com LED](https://arxiv.org/abs/2512.03106v2)
- [AIP Advances — aparelho portátil com Arduino para NV](https://doaj.org/article/2dd9f812b0c64158a0bcca882332c86f)
- [Jacques et al. — polarização nuclear por bombeamento óptico](https://web3.arxiv.org/pdf/0808.0154)
- [Fischer et al. — polarização óptica de ensembles nucleares](https://arxiv.org/pdf/1202.1072)
- [Busaite et al. — polarização dinâmica do ¹⁴N](https://arxiv.org/pdf/2009.10516)
- [arXiv:1912.04840 — SmCo-Gd de −0,001 %/K](https://arxiv.org/pdf/1912.04840)
- [Wikipedia — ímãs de samário-cobalto](https://en.wikipedia.org/wiki/Samarium%E2%80%93cobalt_magnet)
