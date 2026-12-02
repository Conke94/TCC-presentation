# Apresentação do TCC (HTML, CSS e JavaScript)

Gabriel Moro Conke e Patrick Razzoto · UTFPR · defesa em 15/12/2026

## Como apresentar

1. Abra `slide01.html` no Chrome, Edge ou Firefox. Não precisa de internet nem de servidor: as fontes e os dados estão dentro da pasta.
2. Coloque o navegador em tela cheia com **F11** (no Mac, **Ctrl + Cmd + F**). Essa tela cheia continua ativa quando o slide muda.
3. O slide sempre ocupa a maior área 16:9 possível; em telas de outra proporção, sobram faixas brancas.

| Tecla | Ação |
|---|---|
| → ou PageDown | próximo slide |
| ← ou PageUp | slide anterior |
| Home / End | primeiro / último slide |
| ↓ / ↑ | próximo / anterior passo da animação |
| 1 a 9 | ir direto para um passo |

Os passos também podem ser trocados clicando nos botões de cada slide. Os passadores de slide comuns enviam PageDown e PageUp, então funcionam direto.

## Estrutura

```
slide01.html … slide40.html   um arquivo por slide (37 na fala + 3 de apêndice)
_modelo_slide.html            modelo para criar slides novos
assets/
  ordem.js                    ordem dos slides (a numeração do rodapé sai daqui)
  tema.css                    cores, fontes e componentes da identidade "Periódico"
  nav.js                      navegação, escala 16:9 e controle de passos
  graficos.js                 funções comuns dos gráficos em SVG (slides 17 a 39)
  fontes.css                  fontes Fraunces e Inter embutidas (SIL Open Font License)
  dados/                      dados reais usados nos slides 11 a 14, 22 e 27 a 29
  dados/resultados.js         t-SNE, silhueta por k e as 20 sementes (gerado por dados/scripts/exporta_resultados.py)
  img/espectrogramas/         espectrogramas reais da sessão 91
  img/logo-utfpr.svg          (coloque aqui a logo oficial; enquanto não existir, aparece um espaço reservado)
```

## Como editar

- **Texto de um slide:** abra o arquivo do slide e edite o HTML. Cada slide tem seu próprio código no fim do arquivo.
- **Novo slide:** copie `_modelo_slide.html`, dê um nome (por exemplo, `slide16.html`) e acrescente o nome em `assets/ordem.js` na posição desejada. Não é preciso renomear os outros arquivos.
- **Cores e fontes:** ficam em `assets/tema.css`. O amarelo nunca é usado como cor de texto sobre o branco, porque some no projetor.
- **Roteiro:** os slides 5, 18, 24 e 34 repetem o roteiro, cada um com a parte seguinte em destaque.

## O que é real e o que é simulação

- **Dados reais do WiMANS (sessão 91, um voluntário na sala vazia, 5 GHz):** espectro do slide 11, sinal e espectrograma do slide 12, espectrogramas dos slides 13 e 14. Os espectrogramas usam o mesmo pré-processamento do TCC (razão de CSI com antena virtual, filtro de 2 a 100 Hz, 250 Hz, STFT de 0,256 s com passo de 0,016 s; nos slides 13 e 14, soma das 5 primeiras componentes principais; no slide 12, só a primeira) e a mesma escala de cores, então a intensidade pode ser comparada entre atividades. O espectro do slide 11 é o da razão de CSI na grade de 1 kHz, antes do filtro.
- **Scripts que geraram esses dados:** `assets/dados/scripts/` (usam a pasta `comum/` do pacote `tcc-wimans` e as gravações `.mat` da sessão 91).
- **Simulações ilustrativas, indicadas no próprio slide:** slides 2, 4, 6, 8 (passos 4 e 5), 9, 10 e 15.
- **Valores medidos no trabalho citados nos slides:** coerência de fase de 0,03 (CSI bruta) e 0,995 (razão de CSI); ganho automático entre 40 e 63 dB.
- **Canal do WiMANS:** canal 64 (5,32 GHz) em 5 GHz e canal 12 (2,467 GHz) em 2,4 GHz (Huang et al., 2024). Por isso λ ≈ 5,6 cm, λ/2 ≈ 2,8 cm e 1/λ ≈ 18 m⁻¹. O artigo não informa a largura do canal; os slides seguem o TCC, que considera 20 MHz (30 subportadoras do Intel 5300).

## Versão de 01/12/2026

- **Slide 2:** o primeiro pulso que sai do Tx em cada passo desenha os caminhos à medida que passa (direto, móveis e pessoa); depois os caminhos ficam fixos. O sinal no Rx só muda quando o pulso chega por aquele caminho.
- **Slide 15:** sem o detalhamento de CFO, SFO e STO; agora mostra fase bruta → razão com uma antena física (fraca) → antena virtual (pesos do autovetor principal) → resultado.
- **Slides 16 a 40:** fundamentos de agrupamento e avaliação, métodos, resultados, conclusões, encerramento e três slides de apêndice para perguntas da banca.
- **Dados reais nos resultados:** curvas de silhueta e ARI por k (slide 27), as 20 sementes (slide 28) e o mapa t-SNE das 1.782 gravações (slide 29). Os demais números vêm das tabelas do TCC.
- **Ilustrações (indicadas no slide):** slides 16, 17, 20 (sinal) e 21 (mistura das imagens).
- **Tempo sugerido:** cerca de 30 minutos para os slides 1 a 37 (1 minuto por slide, com mais tempo nos de resultados). Se precisar cortar, os primeiros candidatos são os slides 8, 13 e 16.
