# Como contribuir

Obrigado pelo interesse! O projeto aceita contribuições em português ou inglês.

## O que mais ajuda agora

- **Medidas de bancada.** Contraste, fótons por disparo, T2*, polarização nuclear e coeficiente térmico real dos seus ímãs. Elas substituem as hipóteses do modelo.
- **Firmware do sequenciador de pulsos** (VHDL ou Verilog), com resolução de ns e leitura do ADC sincronizada.
- **PCB** do laço de micro-ondas e da bobina de RF nuclear.
- **Modelo físico:** T1, despolarização nuclear pelo laser, as outras orientações de NV, gradiente térmico ímã–diamante e coeficientes térmicos do quadrupolo e do hiperfino.
- **Referências.** Se a compensação térmica ímã–diamante já foi publicada, abra uma *issue* com o link.

## Fluxo

1. Faça um *fork* e crie uma branch.
2. `pip install -e ".[dev]"` e `pytest` antes de abrir o *pull request*.
3. Se mudar a física, rode `ciquanta reproduzir --graficos` e inclua os novos `resultados/` e `figuras/`.
4. Descreva no PR o que mudou e por quê, com a fonte de qualquer constante nova.
