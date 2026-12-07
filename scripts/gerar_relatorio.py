"""Gera relatorio/Relatorio_Simulador_Alocacao_Memoria.docx a partir dos resultados do simulador.
Uso: py scripts/gerar_relatorio.py  (após rodar o simulador e scripts/gerar_graficos.py)
"""
import csv
import os
from collections import defaultdict

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

RES, G = "resultados", os.path.join("relatorio", "graficos")
ALGS = ["First Fit", "Next Fit", "Best Fit", "Worst Fit"]

med = defaultdict(dict)
for r in csv.DictReader(open(os.path.join(RES, "medias.csv"), encoding="utf-8")):
    med[r["algoritmo"]][r["metrica"]] = (float(r["media"]), float(r["desvio_padrao"]))

serie = defaultdict(list)
for r in csv.DictReader(open(os.path.join(RES, "series_temporais.csv"), encoding="utf-8")):
    serie[r["algoritmo"]].append({k: float(v) for k, v in r.items() if k != "algoritmo"})

execs = defaultdict(dict)
for r in csv.DictReader(open(os.path.join(RES, "resultados_execucoes.csv"), encoding="utf-8")):
    execs[int(r["execucao"])][r["algoritmo"]] = int(r["descartados"])


def regime(a, k):  # média do regime de saturação (t >= 60 s)
    v = [s[k] for s in serie[a] if s["segundo"] >= 60]
    return sum(v) / len(v)


def br(x, n=2):
    from decimal import Decimal, ROUND_HALF_UP  # mesmo arredondamento do Java (89,785 -> 89,79)
    v = Decimal(repr(round(x, 6))).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP)
    return f"{v:.{n}f}".replace(".", ",")


def m(a, nome):
    return med[a][nome][0]


vitorias = {a: sum(1 for e in execs.values() if e[a] == min(e.values())) for a in ALGS}
best_vs_worst = sum(1 for e in execs.values() if e["Best Fit"] < e["Worst Fit"])
best_vs_first = sum(1 for e in execs.values() if e["Best Fit"] < e["First Fit"])

doc = Document()
st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(11)
for s in doc.sections:
    s.left_margin = s.right_margin = Cm(2.5)
    s.top_margin = s.bottom_margin = Cm(2)


def h(texto, nivel=1):
    return doc.add_heading(texto, level=nivel)


def p(texto, negrito_prefixo=None):
    par = doc.add_paragraph()
    if negrito_prefixo:
        par.add_run(negrito_prefixo).bold = True
    par.add_run(texto)
    par.paragraph_format.space_after = Pt(6)
    par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return par


def bullet(texto, negrito=None):
    par = doc.add_paragraph(style="List Bullet")
    if negrito:
        par.add_run(negrito).bold = True
    par.add_run(texto)
    return par


def figura(arq, legenda, largura=16):
    doc.add_picture(os.path.join(G, arq), width=Cm(largura))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    c = doc.add_paragraph(legenda)
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.runs[0].italic = True
    c.runs[0].font.size = Pt(9)


def sombrear(celula, cor):
    tcPr = celula._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), cor)
    tcPr.append(shd)


def tabela(cabecalho, linhas, destaque=None):
    t = doc.add_table(rows=1, cols=len(cabecalho))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, c in enumerate(cabecalho):
        cel = t.rows[0].cells[i]
        cel.text = c
        cel.paragraphs[0].runs[0].bold = True
        sombrear(cel, "D9E2F3")
    for li, linha in enumerate(linhas):
        cels = t.add_row().cells
        for i, v in enumerate(linha):
            cels[i].text = str(v)
            if destaque and (li, i) in destaque:
                cels[i].paragraphs[0].runs[0].bold = True
                sombrear(cels[i], "E2EFDA")
    for row in t.rows:
        for i, cel in enumerate(row.cells):
            for par in cel.paragraphs:
                par.alignment = WD_ALIGN_PARAGRAPH.LEFT if i == 0 else WD_ALIGN_PARAGRAPH.CENTER
                for r in par.runs:
                    r.font.size = Pt(9.5)
    doc.add_paragraph()
    return t


# ------------------------------------------------------------------ capa
titulo = doc.add_paragraph()
titulo.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = titulo.add_run("Simulador de Alocação de Memória")
run.bold = True
run.font.size = Pt(24)
run.font.color.rgb = RGBColor(0x1F, 0x3B, 0x64)
sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
sub.add_run("Comparação dos algoritmos First Fit, Next Fit, Best Fit e Worst Fit\n").font.size = Pt(13)
sub.add_run("Sistemas Operacionais — Relatório do Projeto").font.size = Pt(11)
info = doc.add_paragraph()
info.alignment = WD_ALIGN_PARAGRAPH.CENTER
info.add_run("Professora: Roberta\n\n").font.size = Pt(11)
info.add_run("Alunos:\n").bold = True
for nome in ["Carlos Adrians Araujo Damacena", "Jennifer de Sousa", "Kallyl Cantalice",
             "Leonardo Lucas Braz Araújo", "Miguel Oliveira Kanuto Menezes"]:
    info.add_run(nome + "\n").font.size = Pt(11)
info.add_run("\n")
info.add_run("Repositório: github.com/LeonardoAraujoX/Simulador-de-Aloca-o-de-Mem-ria").font.size = Pt(10)

# ------------------------------------------------------------------ 1
h("1. Introdução")
p("Este relatório apresenta o desenvolvimento de um simulador de gerenciamento de memória com partições "
  "variáveis, no qual a memória é representada por uma lista encadeada de segmentos livres e ocupados. "
  "Sobre essa estrutura foram implementados os quatro algoritmos clássicos de alocação — First Fit, Next Fit, "
  "Best Fit e Worst Fit — que foram executados em um cenário dinâmico de chegada e saída de processos. "
  "O objetivo é medir e interpretar o comportamento de cada estratégia quanto ao sucesso de alocação, "
  "à utilização da memória, à fragmentação externa e ao custo de busca.")

# ------------------------------------------------------------------ 2
h("2. Descrição da implementação")
p("O simulador foi escrito em Java (sem bibliotecas externas). Os scripts auxiliares em Python apenas "
  "transformam os arquivos CSV/JSON gerados pelo simulador em gráficos e neste relatório. As classes são:")
tabela(["Classe", "Responsabilidade"], [
    ["Bloco", "Nó da lista encadeada: endereço inicial, tamanho, processo (null = livre/buraco) e ponteiros "
              "para o próximo e o anterior."],
    ["Memoria", "Lista encadeada de 1.000 unidades, ordenada por endereço. Operações alocar() (divide o buraco "
                "em parte ocupada + sobra livre) e desalocar() (libera e une com os buracos vizinhos). "
                "Fornece as métricas instantâneas (ocupação, nº de buracos, maior buraco)."],
    ["Processo", "ID único e incremental + tamanho de alocação."],
    ["GeradorDeProcessos", "Cria processos com ID incremental e tamanho aleatório uniforme em [10, 50]. "
                           "Recebe uma semente para reproduzir a mesma sequência."],
    ["AlgoritmoAlocacao", "Classe abstrata da estratégia de busca; conta cada nó visitado como "
                          "\"bloco examinado\". Subclasses: FirstFit, NextFit, BestFit, WorstFit."],
    ["Simulador", "Executa uma simulação de 100 s e coleta as métricas."],
    ["ResultadoExecucao", "Armazena as métricas de uma execução e as séries por segundo."],
    ["Main", "Executa 100 vezes cada algoritmo, imprime a tabela de médias e grava os CSVs."],
    ["TesteMemoria", "Teste de consistência da lista (contiguidade, soma = 1000, nenhum buraco adjacente "
                     "sem união) após milhares de operações aleatórias."],
])
h("2.1 Lista encadeada e união de buracos", 2)
p("A memória começa com um único nó livre [H 0 1000]. Ao alocar um processo P em um buraco de tamanho t ≥ |P|, "
  "o nó passa a representar P e, se sobrar espaço, um novo nó livre de tamanho t − |P| é inserido logo após ele. "
  "Na desalocação, o nó volta a ser livre e é unido ao próximo nó (se livre) e ao anterior (se livre), cobrindo os "
  "quatro casos vistos em aula (vizinhos ocupado/ocupado, livre/ocupado, ocupado/livre e livre/livre). "
  "A lista é duplamente encadeada para que a união com o vizinho anterior seja feita em O(1). "
  "Dessa forma a lista nunca contém dois buracos adjacentes, invariante verificada pela classe TesteMemoria.")
h("2.2 Dinâmica da simulação", 2)
bullet("Cada execução representa 100 segundos e começa com a memória vazia.")
bullet("A cada segundo, 2 processos são gerados e submetidos ao algoritmo. Se não existir um buraco contíguo "
       "com tamanho suficiente, o processo é descartado.")
bullet("Em seguida, 1 ou 2 processos (sorteio) entre os alocados são removidos aleatoriamente — limitado à "
       "quantidade existente. O espaço liberado fica imediatamente disponível.")
bullet("Ao final de cada segundo são amostradas a ocupação (%), a quantidade de blocos livres e o tamanho do "
       "maior bloco livre; a média dessas 100 amostras é a métrica da execução.")
bullet("Blocos examinados por tentativa = total de nós da lista visitados pelo algoritmo ÷ número de tentativas "
       "de alocação (200 por execução, incluindo as que resultaram em descarte).")
bullet("Cada algoritmo é executado 100 vezes. A execução i usa a mesma semente (2026 + i) nos quatro "
       "algoritmos, de modo que todos recebem exatamente a mesma sequência de processos (tamanhos) e de "
       "sorteios de remoção — uma comparação pareada e justa.")
h("2.3 Como executar", 2)
p("javac -encoding UTF-8 -d bin src/simulador/*.java\n"
  "java -cp bin simulador.Main              (100 execuções por algoritmo)\n"
  "java -cp bin simulador.Main --demo 5     (passo a passo dos 5 primeiros segundos)\n"
  "java -cp bin simulador.TesteMemoria      (testes de consistência)").runs[0].font.name = "Consolas"

# ------------------------------------------------------------------ 3
h("3. Algoritmos implementados")
bullet(" percorre a lista a partir do início e usa o primeiro buraco com tamanho suficiente. É simples e "
       "rápido, mas concentra pequenos buracos no início da memória, que passam a ser examinados em toda busca.",
       "First Fit:")
bullet(" igual ao First Fit, porém a busca começa no ponto em que a última alocação terminou e percorre a "
       "lista de forma circular. Na implementação, o ponteiro guarda o nó seguinte ao último alocado; se esse "
       "nó for absorvido em uma união de buracos, o ponteiro passa para o nó que o absorveu.",
       "Next Fit:")
bullet(" percorre a lista inteira e escolhe o menor buraco que comporta o processo (parando antes apenas "
       "num encaixe exato). Minimiza a sobra de cada alocação e preserva os buracos grandes.",
       "Best Fit:")
bullet(" percorre a lista inteira e escolhe o maior buraco, na intenção de que a sobra seja grande o "
       "bastante para ser reutilizada.", "Worst Fit:")

# ------------------------------------------------------------------ 4
h("4. Resultados")
p("A Tabela 1 resume as médias (± desvio padrão) das 100 execuções de cada algoritmo. Em destaque, o "
  "melhor valor de cada métrica.")
nomes = [("Processos alocados", 2, max), ("Processos descartados", 2, min), ("Taxa de sucesso (%)", 2, max),
         ("Ocupação média (%)", 2, max), ("Blocos livres (média)", 2, min), ("Maior bloco livre (média)", 1, max),
         ("Blocos examinados/tentativa", 2, min)]
linhas, dest = [], set()
for li, (nome, casas, melhor) in enumerate(nomes):
    vals = [m(a, nome) for a in ALGS]
    linhas.append([nome] + [f"{br(m(a, nome), casas)} ± {br(med[a][nome][1], casas)}" for a in ALGS])
    dest.add((li, 1 + vals.index(melhor(vals))))
tabela(["Métrica"] + ALGS, linhas, dest)
c = doc.paragraphs[-1]
c.add_run("Tabela 1 — Médias de 100 execuções (200 processos gerados por execução).").italic = True

figura("painel_metricas.png", "Figura 1 — Métricas médias por algoritmo; barras de erro indicam o desvio padrão.", 17)

p("Como as execuções são pareadas (mesma sequência de processos), também foi contado em quantas das 100 "
  "execuções cada algoritmo obteve o menor número de descartes (empates contam para todos os empatados):")
tabela(["", *ALGS], [["Execuções com menor nº de descartes"] + [str(vitorias[a]) for a in ALGS]])
p(f"O Best Fit descartou menos que o Worst Fit em {best_vs_worst} das 100 execuções e menos que o First Fit em "
  f"{best_vs_first}. Assim, embora as diferenças nas médias pareçam pequenas diante do desvio padrão (que reflete "
  "sobretudo a variação entre sequências de processos), a comparação execução a execução mostra que a ordenação "
  "dos algoritmos é consistente.")

h("4.1 Evolução no tempo", 2)
p("As séries temporais (média das 100 execuções em cada segundo) mostram duas fases distintas. Como entram em "
  "média 2 × 30 = 60 unidades por segundo e saem em média 1,5 processos (≈ 45 unidades), a memória enche de forma "
  "praticamente linear até cerca de 45–55 s; nessa fase quase não há descartes e os quatro algoritmos se comportam "
  "de forma idêntica. A partir daí a memória entra em regime de saturação, os descartes começam e as estratégias "
  "se diferenciam.")
figura("serie_ocupacao.png", "Figura 2 — Ocupação da memória ao longo do tempo.", 15)
figura("serie_descartes.png", "Figura 3 — Descartes acumulados ao longo do tempo.", 15)
tabela(["Regime de saturação (t ≥ 60 s)", *ALGS], [
    ["Ocupação média (%)"] + [br(regime(a, "ocupacao"), 1) for a in ALGS],
    ["Memória livre (%)"] + [br(100 - regime(a, "ocupacao"), 1) for a in ALGS],
    ["Blocos livres"] + [br(regime(a, "blocos_livres"), 1) for a in ALGS],
    ["Maior bloco livre"] + [br(regime(a, "maior_bloco_livre"), 1) for a in ALGS],
])
figura("serie_maior_bloco.png", "Figura 4 — Tamanho do maior bloco livre ao longo do tempo.", 15)
figura("serie_blocos_livres.png", "Figura 5 — Quantidade de blocos livres (buracos) ao longo do tempo.", 15)
figura("mapa_memoria_t100.png", "Figura 6 — Estado da memória ao final da execução 1 (mesma sequência de "
       "processos para os quatro algoritmos).", 17)

# ------------------------------------------------------------------ 5
fm = {a: m(a, "Maior bloco livre (média)") for a in ALGS}
ex = {a: m(a, "Blocos examinados/tentativa") for a in ALGS}
tx = {a: m(a, "Taxa de sucesso (%)") for a in ALGS}
oc = {a: m(a, "Ocupação média (%)") for a in ALGS}
h("5. Análise comparativa")
p(f"O Best Fit obteve a maior taxa de sucesso ({br(tx['Best Fit'])}%) e a maior ocupação média "
  f"({br(oc['Best Fit'])}%). Ao escolher o menor buraco suficiente, ele deixa sobras pequenas e preserva os "
  "buracos grandes para processos grandes. Como os processos têm no mínimo 10 unidades, uma parte das sobras "
  "minúsculas que a literatura aponta como desvantagem do Best Fit acaba sendo pouco frequente neste cenário: "
  "muitas vezes o encaixe é exato ou a sobra ainda serve para um processo pequeno.", "Taxa de sucesso e ocupação. ")
p(f"O Worst Fit teve o pior resultado ({br(tx['Worst Fit'])}% de sucesso e {br(oc['Worst Fit'])}% de ocupação). "
  "Ao sempre quebrar o maior buraco, ele elimina rapidamente as áreas grandes; quando chega um processo de 45–50 "
  "unidades, não há mais buraco que o comporte, mesmo havendo memória livre total suficiente. No regime de "
  f"saturação ele mantém cerca de {br(100 - regime('Worst Fit', 'ocupacao'), 0)}% da memória livre, contra "
  f"{br(100 - regime('Best Fit', 'ocupacao'), 0)}% do Best Fit — memória que existe mas não pode ser usada.")
p(f"First Fit e Next Fit ficaram em posição intermediária e praticamente empatados em sucesso "
  f"({br(tx['First Fit'])}% e {br(tx['Next Fit'])}%). O First Fit tende a se aproximar do Best Fit porque o "
  "início da memória é preenchido de forma compacta e o final permanece como uma grande reserva.")
p(f"O tamanho médio do maior bloco livre foi muito maior no Best Fit ({br(fm['Best Fit'], 0)}) e no First Fit "
  f"({br(fm['First Fit'], 0)}) do que no Next Fit ({br(fm['Next Fit'], 0)}) e no Worst Fit ({br(fm['Worst Fit'], 0)}). "
  "A diferença surge principalmente na fase de enchimento: First Fit e Best Fit empilham os processos no início "
  "da memória e mantêm intacto o grande buraco final, enquanto o Next Fit avança circularmente e o Worst Fit "
  "sempre corta o maior buraco, espalhando as alocações por toda a memória. No regime de saturação os quatro "
  "convergem para um maior buraco em torno de 50 unidades — o próprio tamanho máximo de processo — o que explica "
  "por que os descartes passam a ocorrer.", "Maior bloco livre. ")
p(f"O Next Fit foi de longe o mais barato ({br(ex['Next Fit'], 1)} blocos examinados por tentativa), seguido do "
  f"First Fit ({br(ex['First Fit'], 1)}). Best Fit ({br(ex['Best Fit'], 1)}) e Worst Fit ({br(ex['Worst Fit'], 1)}) "
  "precisam percorrer a lista inteira em quase toda tentativa, pois só sabem qual é o menor/maior buraco depois "
  "de ver todos. O First Fit paga um custo intermediário porque os pequenos buracos que se acumulam no início da "
  "lista são examinados repetidamente; o Next Fit evita isso começando de onde parou.", "Custo de busca. ")

# ------------------------------------------------------------------ 6
h("6. Fragmentação externa")
p("Fragmentação externa é a situação em que a memória livre total seria suficiente para atender a uma "
  "requisição, mas está dividida em vários buracos não contíguos, nenhum grande o bastante. A simulação a "
  "evidencia com clareza: no regime de saturação há entre "
  f"{br(100 - regime('Best Fit', 'ocupacao'), 0)}% e {br(100 - regime('Worst Fit', 'ocupacao'), 0)}% da memória "
  f"livre (≈ {br(10 * (100 - regime('Best Fit', 'ocupacao')), 0)}–{br(10 * (100 - regime('Worst Fit', 'ocupacao')), 0)} "
  f"unidades), distribuída em cerca de {br(regime('First Fit', 'blocos_livres'), 0)} buracos, cujo maior tem em média "
  "pouco mais de 50 unidades. Portanto, praticamente todos os descartes registrados são consequência da "
  "fragmentação externa, e não de falta de memória: um processo de 40 unidades pode ser recusado com 200 "
  "unidades livres na memória.")
p("A Figura 6 ilustra o padrão de cada algoritmo para a mesma sequência de processos. O Worst Fit apresenta a "
  "menor ocupação e buracos de tamanho médio espalhados por toda a memória. O Best Fit concentra os processos "
  "e mantém alguns buracos maiores. O First Fit deixa os buracos pequenos próximos ao início da lista, e o Next "
  "Fit distribui os buracos de forma mais uniforme ao longo do endereço.")
p("A união de buracos adjacentes na desalocação é essencial para conter a fragmentação; ainda assim, ela não a "
  "elimina, pois dois buracos separados por um processo ativo não podem ser unidos. A solução completa seria a "
  "compactação (mover processos para juntar os buracos), que tem alto custo de CPU e exige realocação dinâmica, "
  "ou a adoção de paginação, que elimina a fragmentação externa ao dividir a memória em quadros de tamanho fixo.")

# ------------------------------------------------------------------ 7
h("7. Vantagens e desvantagens")
tabela(["Algoritmo", "Vantagens", "Desvantagens", "Quando usar"], [
    ["First Fit", "Simples; busca razoavelmente rápida; boa utilização, próxima do Best Fit; preserva o grande "
                  "buraco do final da memória.",
     "Acumula buracos pequenos no início da lista, que são reexaminados em toda busca.",
     "Uso geral: bom equilíbrio entre custo e aproveitamento."],
    ["Next Fit", "Menor custo de busca (≈ metade do First Fit); distribui as alocações pela memória.",
     "Quebra o buraco grande do final; maior bloco livre menor; utilização ligeiramente inferior ao First Fit.",
     "Quando o tempo de alocação é crítico e a carga é alta, ou com listas de buracos muito longas."],
    ["Best Fit", "Maior taxa de sucesso e maior ocupação; preserva buracos grandes para processos grandes.",
     "Percorre toda a lista (custo alto); tende a gerar sobras pequenas quando os tamanhos são muito variados.",
     "Quando a memória é escassa e cada recusa é cara; pedidos de tamanhos variados com mínimo razoável."],
    ["Worst Fit", "Sobras maiores, que podem ser reaproveitadas quando os pedidos são todos pequenos.",
     "Pior sucesso e ocupação; destrói os buracos grandes; custo de busca máximo.",
     "Raramente; apenas com processos pequenos e homogêneos ou com lista ordenada por tamanho (heap)."],
])

# ------------------------------------------------------------------ 8
h("8. Considerações finais")
p("No cenário simulado — memória de 1.000 unidades, processos de 10 a 50 unidades e carga que leva a memória "
  "à saturação em cerca de 50 s — o Best Fit foi o algoritmo mais eficiente no uso da memória, com a maior taxa "
  "de sucesso, a maior ocupação e vantagem consistente nas comparações pareadas, porém com o maior custo de "
  "busca junto do Worst Fit. O Worst Fit foi o pior em todos os critérios de utilização, confirmando que "
  "fragmentar sistematicamente os maiores buracos é prejudicial quando existem requisições grandes. O First Fit "
  "ofereceu o melhor compromisso entre qualidade e custo, e o Next Fit se destacou pela busca mais barata com "
  "perda pequena de aproveitamento.")
p("As diferenças de taxa de sucesso entre os algoritmos são da ordem de 1–2 pontos percentuais, pequenas em "
  "comparação com o efeito da fragmentação externa em si, que mantém de 18% a 28% da memória inutilizada no "
  "regime saturado. Isso mostra que a escolha do algoritmo atenua, mas não resolve, o problema da fragmentação "
  "em partições variáveis — motivo pelo qual os sistemas operacionais modernos adotam paginação. Em contextos "
  "de alocação contígua (alocadores de heap, por exemplo), a escolha deve considerar o compromisso entre "
  "custo de busca (favorável a Next/First Fit) e aproveitamento (favorável a Best/First Fit), podendo-se ainda "
  "usar listas segregadas por tamanho para reduzir o custo do Best Fit.")

os.makedirs("relatorio", exist_ok=True)
saida = os.path.join("relatorio", "Relatorio_Simulador_Alocacao_Memoria.docx")
doc.save(saida)
print("Relatório gerado:", saida)
