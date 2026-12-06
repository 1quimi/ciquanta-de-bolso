# Ciquanta de Bolso: hardware

## Lista de materiais

O aparelho completo custa algo entre R$ 6,5 mil e R$ 20 mil em peças. O diamante responde por quase metade. As faixas são **estimativas de projeto** e precisam de cotação antes da compra.

| Bloco | Componente sugerido | Faixa estimada (R$) |
| --- | --- | --- |
| Qubit | Diamante CVD monocristal com NV em ensemble, ~3 × 3 × 0,5 mm, T2* ≥ 0,3 µs (a Fase 1 pode usar microdiamantes em pó) | 3.000–8.000 |
| Luz | Laser 520 nm, ~100 mW, com entrada TTL para pulsos | 300–800 |
| Luz | Filtro passa-longa 650 nm e lente coletora | 300–700 |
| Leitura | Fotodiodo de silício, amplificador de transimpedância e ADC rápido | 300–1.500 |
| Micro-ondas | Sintetizador ADF4351 (35 MHz–4,4 GHz) | 150–300 |
| Micro-ondas | Chave de RF rápida (comutação em ns) | 100–700 |
| Micro-ondas | Amplificador de ~10 W em 1,4 GHz | 600–2.000 |
| Antenas | Laço de micro-ondas em PCB e bobina de RF para o núcleo | 100–300 |
| RF nuclear | DDS (AD9850 ou similar) para 3–5 MHz e amplificador | 100–400 |
| Controle | FPGA como sequenciador de pulsos | 150–1.200 |
| Host | Raspberry Pi 5 com compilador de circuitos e interface web | 600–900 |
| Campo | Ímãs SmCo comum + SmCo-Gd empilhados e suporte com ajuste angular fino | 300–1.500 |
| Térmica | Pastilha Peltier (TEC), driver e termistores | 150–400 |
| Estrutura | Caixa, power bank USB-C de 100 Wh e cabos | 400–900 |
| **Total** | | **6.550–19.600** |

**Suporte do ímã.** É a peça mecânica mais crítica. Perto de 51 mT, um desalinhamento de um décimo de grau entre o campo e o eixo do NV pode destruir quase toda a polarização do núcleo ([Busaite et al.](https://arxiv.org/pdf/2009.10516)). O suporte precisa de ajuste fino de ângulo e de trava contra vibração no transporte. Ímã e diamante devem ficar no mesmo bloco térmico, a menos de ~2 K um do outro.

## Roteiro de construção

Cada fase tem um critério de passagem, medido antes de gastar com a seguinte.

1. **Fase 0 — gêmeo digital.** Este simulador vira a referência de cada pulso. Passa quando `ciquanta reproduzir` reproduz as figuras do README.
2. **Fase 1 — um qubit contínuo (ODMR).** Diamante, laser, ADF4351 e fotodiodo, sem pulsos. Passa quando a linha de ressonância aparece e fótons e contraste reais são medidos; esses valores substituem as hipóteses de `ciquanta leitura`.
3. **Fase 2 — um qubit pulsado.** FPGA como sequenciador, chave de RF e amplificador. Passa com oscilações de Rabi de pelo menos 5 MHz e com T2* e eco de Hahn medidos.
4. **Fase 3 — segundo qubit.** Ímã a 51 mT, alinhamento angular e bobina de RF nuclear. Passa quando as três linhas hiperfinas, separadas por 2,16 MHz, aparecem resolvidas e a polarização nuclear passa de 70 %.
5. **Fase 4 — portas e algoritmo.** CNOT seletiva, estado de Bell e Deutsch com eco; depois o ímã casado num ciclo térmico de 20 a 30 °C. Passa com acerto bruto de pelo menos 75 % nos quatro oráculos, estável em ±2 K.
6. **Fase 5 — empacotamento.** Caixa, bateria, interface web e entrada de circuitos em OpenQASM. Passa quando roda 3 horas fora da bancada.

Depois disso, o caminho para 3 ou 4 qubits é usar núcleos de carbono-13 vizinhos de um único NV, o que pede óptica confocal.

## Segurança

- Laser de 100 mW em 520 nm é classe 3B: use óculos de proteção para essa faixa e caixa fechada com intertravamento. A versão com LED ([Williams et al.](https://arxiv.org/abs/2512.03106v2)) dispensa isso.
- O amplificador de micro-ondas de 10 W não deve operar sem carga (antena) conectada.
- Ímãs de terras raras se atraem com força e podem esmagar dedos e quebrar ao colidir.
