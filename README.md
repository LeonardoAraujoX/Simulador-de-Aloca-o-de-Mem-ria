# Simulador de Alocação de Memória

Simulador de gerenciamento de memória com partições variáveis que implementa, executa e compara os algoritmos
**First Fit**, **Next Fit**, **Best Fit** e **Worst Fit**. A memória (1.000 unidades) é representada por uma
**lista encadeada** de segmentos livres e ocupados, com união de buracos adjacentes na desalocação.

**Professora:** Roberta

**Alunos:** Carlos Adrians Araujo Damacena, Jennifer de Sousa, Kallyl Cantalice, Leonardo Lucas Braz Araújo,
Miguel Oliveira Kanuto Menezes

## Entregas

| Item | Local |
|------|-------|
| Código-fonte (Java) | [`src/simulador/`](src/simulador) |
| Relatório | [`relatorio/Relatorio_Simulador_Alocacao_Memoria.docx`](relatorio/Relatorio_Simulador_Alocacao_Memoria.docx) |
| Gráficos | [`relatorio/graficos/`](relatorio/graficos) |
| Vídeo de apresentação (6min35s, sem áudio) | [`video/apresentacao_simulador.mp4`](video/apresentacao_simulador.mp4) |
| Resultados brutos (CSV/JSON) | [`resultados/`](resultados) |

## Como executar

Requer Java 21+.

```bash
javac -encoding UTF-8 -d bin src/simulador/*.java
java -cp bin simulador.Main               # 100 execuções de cada algoritmo -> tabela + CSVs em resultados/
java -cp bin simulador.Main --demo 5      # passo a passo dos 5 primeiros segundos de cada algoritmo
java -cp bin simulador.Main --execucoes 50 --semente 7
java -cp bin simulador.TesteMemoria       # testes de consistência da lista encadeada
```

Para regenerar gráficos, relatório e vídeo (Python 3 com `matplotlib python-docx imageio-ffmpeg pillow numpy`):

```bash
py scripts/gerar_graficos.py
py scripts/gerar_relatorio.py
py scripts/gerar_video.py
```

## Estrutura

| Classe | Função |
|--------|--------|
| `Bloco` | nó da lista encadeada (início, tamanho, processo ou livre, próximo/anterior) |
| `Memoria` | lista de 1.000 unidades; `alocar`, `desalocar` (com união de buracos) e métricas |
| `Processo` | ID único incremental e tamanho |
| `GeradorDeProcessos` | gera processos com tamanho aleatório em [10, 50] |
| `AlgoritmoAlocacao` | estratégia abstrata + contagem de blocos examinados |
| `FirstFit`, `NextFit`, `BestFit`, `WorstFit` | os quatro algoritmos |
| `Simulador` | 100 s: 2 chegadas/s, 1–2 remoções aleatórias/s, coleta de métricas |
| `Main` | 100 execuções × 4 algoritmos (mesma semente por execução → comparação justa) |
| `TesteMemoria` | verifica as invariantes da lista após milhares de operações |

## Resultados (médias de 100 execuções)

| Métrica | First Fit | Next Fit | Best Fit | Worst Fit |
|---|---|---|---|---|
| Processos alocados | 179,57 | 179,67 | **181,09** | 177,86 |
| Processos descartados | 20,43 | 20,33 | **18,91** | 22,14 |
| Taxa de sucesso (%) | 89,79 | 89,84 | **90,55** | 88,93 |
| Ocupação média (%) | 58,05 | 57,33 | **59,27** | 54,15 |
| Blocos livres (média) | 9,85 | 10,11 | **9,50** | 10,10 |
| Maior bloco livre (média) | 290,07 | 199,93 | **293,46** | 177,74 |
| Blocos examinados/tentativa | 18,85 | **8,97** | 28,55 | 29,27 |

![Painel de métricas](relatorio/graficos/painel_metricas.png)
