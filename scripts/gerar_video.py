"""Gera o vídeo de apresentação (sem áudio, <= 7 min) a partir das saídas reais do simulador.
Uso: py scripts/gerar_video.py   (após rodar o simulador e scripts/gerar_graficos.py)
Saída: video/apresentacao_simulador.mp4
"""
import csv
import json
import os
import re

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1280, 720, 24
FONTS = "C:/Windows/Fonts/"
F = lambda n, s: ImageFont.truetype(FONTS + n, s)
SANS, BOLD, MONO = "arial.ttf", "arialbd.ttf", "consola.ttf"

BG, INK, INK2, LINE = (250, 250, 250), (31, 31, 31), (107, 107, 107), (225, 225, 225)
NAVY, TERM_BG, TERM_FG = (31, 59, 100), (24, 26, 31), (220, 223, 228)
ALGS = ["First Fit", "Next Fit", "Best Fit", "Worst Fit"]
COR = {"First Fit": (37, 125, 224), "Next Fit": (244, 114, 48), "Best Fit": (0, 184, 148), "Worst Fit": (242, 166, 0)}
LIVRE, RED = (236, 236, 236), (214, 40, 57)

os.makedirs("video", exist_ok=True)
SAIDA = os.path.join("video", "apresentacao_simulador.mp4")
writer = imageio_ffmpeg.write_frames(SAIDA, (W, H), fps=FPS, codec="libx264", pix_fmt_out="yuv420p",
                                     quality=8, macro_block_size=1, audio_path=None)
writer.send(None)
total_frames = 0
ESCALA_TEMPO = 0.93  # ajuste global para manter o vídeo abaixo de 7 min


def emit(img, segundos):
    global total_frames
    n = max(1, round(segundos * ESCALA_TEMPO * FPS))
    buf = np.asarray(img.convert("RGB"), dtype=np.uint8).tobytes()
    for _ in range(n):
        writer.send(buf)
    total_frames += n


def escurecer(c, f=0.6):
    return tuple(int(x * f) for x in c)


def clarear(c, f=0.55):
    return tuple(int(x + (255 - x) * f) for x in c)


def quebrar(texto, fonte, largura, d):
    linhas = []
    for par in texto.split("\n"):
        atual = ""
        for palavra in par.split(" "):
            teste = (atual + " " + palavra).strip()
            if d.textlength(teste, font=fonte) <= largura:
                atual = teste
            else:
                linhas.append(atual)
                atual = palavra
        linhas.append(atual)
    return linhas


def base(titulo=None, secao=None):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    if titulo:
        d.rectangle([0, 0, W, 78], fill=NAVY)
        d.text((48, 20), titulo, font=F(BOLD, 32), fill="white")
        if secao:
            d.text((W - 48, 30), secao, font=F(SANS, 18), fill=(190, 205, 230), anchor="ra")
    d.text((W - 24, H - 22), "Simulador de Alocação de Memória", font=F(SANS, 13), fill=(170, 170, 170), anchor="rs")
    return img, d


def texto_bloco(d, x, y, texto, tamanho=24, largura=1180, cor=INK, fonte=SANS, entre=1.45):
    f = F(fonte, tamanho)
    for linha in quebrar(texto, f, largura, d):
        d.text((x, y), linha, font=f, fill=cor)
        y += int(tamanho * entre)
    return y


def bullets(d, x, y, itens, tamanho=24, largura=1120, gap=12):
    for it in itens:
        d.ellipse([x, y + tamanho * 0.42 - 5, x + 10, y + tamanho * 0.42 + 5], fill=NAVY)
        negrito, _, resto = it.partition("|") if "|" in it else ("", "", it)
        xx = x + 26
        if negrito:
            d.text((xx, y), negrito, font=F(BOLD, tamanho), fill=INK)
            xx2 = xx + d.textlength(negrito + " ", font=F(BOLD, tamanho))
            linhas = quebrar(resto.strip(), F(SANS, tamanho), largura - (xx2 - xx), d)
            d.text((xx2, y), linhas[0], font=F(SANS, tamanho), fill=INK)
            resto_txt = " ".join(linhas[1:])
            y += int(tamanho * 1.4)
            if resto_txt:
                y = texto_bloco(d, xx, y, resto_txt, tamanho, largura)
        else:
            y = texto_bloco(d, xx, y, it, tamanho, largura)
        y += gap
    return y


def slide(titulo, secao, itens, segundos, intro=None, tamanho=26):
    img, d = base(titulo, secao)
    y = 120
    if intro:
        y = texto_bloco(d, 60, y, intro, tamanho, 1160, INK2) + 14
    bullets(d, 60, y, itens, tamanho)
    emit(img, segundos)


def legenda(d, texto, y=H - 70):
    f = F(SANS, 21)
    linhas = quebrar(texto, f, 1150, d)
    alt = len(linhas) * 28 + 18
    d.rounded_rectangle([50, y - alt + 40, W - 50, y + 40], radius=10, fill=(255, 255, 255), outline=LINE, width=2)
    yy = y - alt + 50
    for l in linhas:
        d.text((W // 2, yy), l, font=f, fill=INK, anchor="ma")
        yy += 28


# =========================================================================== 1. abertura
img, d = base()
d.rectangle([0, 0, W, H], fill=NAVY)
d.text((W // 2, 230), "Simulador de Alocação de Memória", font=F(BOLD, 56), fill="white", anchor="mm")
d.text((W // 2, 300), "First Fit  ·  Next Fit  ·  Best Fit  ·  Worst Fit", font=F(SANS, 30), fill=(200, 215, 240), anchor="mm")
for i, a in enumerate(ALGS):
    d.rounded_rectangle([290 + i * 180, 360, 450 + i * 180, 376], radius=8, fill=COR[a])
d.text((W // 2, 440), "Sistemas Operacionais — Projeto", font=F(SANS, 26), fill="white", anchor="mm")
d.text((W // 2, 490), "Memória como lista encadeada · 100 s por execução · 100 execuções por algoritmo",
       font=F(SANS, 20), fill=(190, 205, 230), anchor="mm")
d.text((W // 2, 640), "(vídeo sem áudio — acompanhe as legendas)", font=F(SANS, 18), fill=(160, 180, 210), anchor="mm")
emit(img, 7)

slide("Roteiro", "Introdução", [
    "1.|Objetivo e parâmetros da simulação",
    "2.|Implementação: classes, lista encadeada, alocação e união de buracos",
    "3.|Os quatro algoritmos no código",
    "4.|Simulador em execução (testes, passo a passo e animação da memória)",
    "5.|Resultados das 100 execuções: tabelas e gráficos",
    "6.|Fragmentação externa, vantagens/desvantagens e conclusões",
], 9)

slide("Objetivo e parâmetros", "1. Objetivo", [
    "Memória:|1.000 unidades, representada por uma lista encadeada de segmentos livres (H) e ocupados (P).",
    "Processos:|ID único e incremental; tamanho aleatório entre 10 e 50 unidades (GeradorDeProcessos).",
    "A cada segundo:|chegam 2 processos; depois 1 ou 2 processos alocados são removidos aleatoriamente.",
    "Sem espaço contíguo suficiente:|o processo é descartado.",
    "Duração:|100 segundos por execução, sempre começando com a memória vazia.",
    "Repetição:|100 execuções por algoritmo; a execução i usa a mesma semente nos 4 algoritmos (mesmos processos e sorteios) → comparação justa e pareada.",
], 16, intro="Implementar, executar e comparar First Fit, Next Fit, Best Fit e Worst Fit em um ambiente de alocação e desalocação dinâmica.", tamanho=24)

# =========================================================================== 2. implementação
img, d = base("Estrutura do código (Java)", "2. Implementação")
classes = [
    ("Bloco", "nó da lista: início, tamanho, processo (null = livre), próximo, anterior"),
    ("Memoria", "lista encadeada de 1.000 un.; alocar(), desalocar() com união; métricas"),
    ("Processo", "ID único + tamanho"),
    ("GeradorDeProcessos", "IDs incrementais; tamanho uniforme em [10, 50] com semente"),
    ("AlgoritmoAlocacao", "classe abstrata: buscar(memória, tamanho) + contador de blocos examinados"),
    ("FirstFit / NextFit / BestFit / WorstFit", "as quatro estratégias de busca"),
    ("Simulador", "laço de 100 s: 2 chegadas, 1–2 remoções, amostragem das métricas"),
    ("Main", "100 execuções × 4 algoritmos; tabela de médias e CSVs"),
    ("TesteMemoria", "verifica a consistência da lista após milhares de operações"),
]
y = 112
for nome, desc in classes:
    d.rounded_rectangle([60, y, 470, y + 50], radius=8, fill=(232, 238, 248))
    d.text((76, y + 25), nome, font=F(BOLD, 19), fill=NAVY, anchor="lm")
    d.text((494, y + 25), desc, font=F(SANS, 20), fill=INK, anchor="lm")
    y += 60
emit(img, 14)

# lista encadeada: diagrama de alocação e união
def no(d, x, y, rotulo, ini, tam, livre, w=150, destaque=None):
    cor = LIVRE if livre else (198, 219, 245)
    d.rounded_rectangle([x, y, x + w, y + 64], radius=8, fill=cor, outline=destaque or (150, 150, 150), width=3 if destaque else 1)
    d.text((x + w / 2, y + 20), rotulo, font=F(BOLD, 20), fill=INK, anchor="mm")
    d.text((x + w / 2, y + 46), f"início {ini} · tam {tam}", font=F(SANS, 15), fill=INK2, anchor="mm")


def seta(d, x1, x2, y):
    d.line([x1, y, x2 - 6, y], fill=INK2, width=3)
    d.polygon([(x2, y), (x2 - 10, y - 6), (x2 - 10, y + 6)], fill=INK2)


img, d = base("Lista encadeada: alocação e união de buracos", "2. Implementação")
d.text((60, 105), "Alocar P7 (30 un.) no buraco [H 40 100]: o nó vira P7 e a sobra vira um novo buraco", font=F(BOLD, 21), fill=INK)
xs = [60, 260, 460]
for x, (r, i, t, l) in zip(xs, [("P3", 0, 40, False), ("H", 40, 100, True), ("P5", 140, 25, False)]):
    no(d, x, 145, r, i, t, l)
for x in xs[:-1]:
    seta(d, x + 150, x + 200, 177)
d.text((660, 177), "→", font=F(BOLD, 40), fill=NAVY, anchor="lm")
xs2 = [720, 880, 1040]
dados = [("P7", 40, 30, False, NAVY), ("H", 70, 70, True, NAVY), ("P5", 140, 25, False, None)]
no(d, 720, 145, "P3", 0, 40, False, w=0) if False else None
for x, (r, i, t, l, dest) in zip(xs2, dados):
    no(d, x, 145, r, i, t, l, w=140, destaque=dest)
for x in xs2[:-1]:
    seta(d, x + 140, x + 160, 177)
d.text((720, 222), "(…P3 continua antes de P7)", font=F(SANS, 15), fill=INK2)

d.text((60, 280), "Desalocar: o nó liberado é unido aos vizinhos livres (4 casos vistos em aula)", font=F(BOLD, 21), fill=INK)
casos = [("ocupado | X | ocupado", "X vira buraco"), ("livre | X | ocupado", "une com o anterior"),
         ("ocupado | X | livre", "une com o próximo"), ("livre | X | livre", "três viram um só buraco")]
for k, (c1, c2) in enumerate(casos):
    x = 60 + k * 295
    d.rounded_rectangle([x, 320, x + 275, 400], radius=8, fill="white", outline=LINE, width=2)
    d.text((x + 137, 345), c1, font=F(MONO, 18), fill=INK, anchor="mm")
    d.text((x + 137, 377), c2, font=F(SANS, 17), fill=INK2, anchor="mm")
codigo = """public Bloco desalocar(Processo p) {
    Bloco b = ...;            // nó que contém p
    b.processo = null;        // vira buraco
    if (b.proximo != null && b.proximo.isLivre()) {   // une com o próximo
        b.tamanho += b.proximo.tamanho;  b.proximo = b.proximo.proximo; ...
    }
    if (b.anterior != null && b.anterior.isLivre()) { // une com o anterior
        b.anterior.tamanho += b.tamanho; b.anterior.proximo = b.proximo; ...
    }
}"""
d.rounded_rectangle([60, 420, W - 60, 680], radius=10, fill=TERM_BG)
yy = 436
for l in codigo.split("\n"):
    d.text((80, yy), l, font=F(MONO, 18), fill=TERM_FG)
    yy += 23
emit(img, 18)

# =========================================================================== 3. algoritmos no código
ALG_COD = {
    "First Fit": ("Percorre a lista desde o início e usa o PRIMEIRO buraco que cabe.",
                  """for (Bloco b = memoria.getCabeca(); b != null; b = b.proximo) {
    blocosExaminados++;
    if (b.isLivre() && b.tamanho >= tamanho) return b;
}
return null;   // nenhum buraco contíguo suficiente -> descarte"""),
    "Next Fit": ("Como o First Fit, mas começa onde a última alocação parou e percorre a lista em círculo.",
                 """Bloco inicio = ponteiroValido(memoria);   // nó após a última alocação
Bloco b = inicio;
do {
    blocosExaminados++;
    if (b.isLivre() && b.tamanho >= tamanho) return b;
    b = (b.proximo != null) ? b.proximo : memoria.getCabeca();  // circular
} while (b != inicio);
return null;"""),
    "Best Fit": ("Percorre a lista inteira e escolhe o MENOR buraco que cabe (para antes só num encaixe exato).",
                 """Bloco melhor = null;
for (Bloco b = memoria.getCabeca(); b != null; b = b.proximo) {
    blocosExaminados++;
    if (b.isLivre() && b.tamanho >= tamanho
            && (melhor == null || b.tamanho < melhor.tamanho)) {
        melhor = b;
        if (b.tamanho == tamanho) break;   // encaixe perfeito
    }
}
return melhor;"""),
    "Worst Fit": ("Percorre a lista inteira e escolhe o MAIOR buraco disponível.",
                  """Bloco pior = null;
for (Bloco b = memoria.getCabeca(); b != null; b = b.proximo) {
    blocosExaminados++;
    if (b.isLivre() && b.tamanho >= tamanho
            && (pior == null || b.tamanho > pior.tamanho)) pior = b;
}
return pior;"""),
}
for a in ALGS:
    img, d = base(f"Algoritmo: {a}", "3. Algoritmos")
    d.rectangle([0, 78, 14, H], fill=COR[a])
    y = texto_bloco(d, 60, 112, ALG_COD[a][0], 26, 1160, INK)
    linhas = ALG_COD[a][1].split("\n")
    d.rounded_rectangle([60, y + 20, W - 60, y + 50 + len(linhas) * 27], radius=10, fill=TERM_BG)
    yy = y + 36
    for l in linhas:
        d.text((84, yy), l, font=F(MONO, 20), fill=TERM_FG)
        yy += 27
    d.text((60, H - 70), "Cada nó visitado na lista conta como 1 \"bloco examinado\".", font=F(SANS, 19), fill=INK2)
    emit(img, 10)


# =========================================================================== 4. terminal
def terminal(titulo, secao, comando, linhas, segundos_digitar, segundos_final, tamanho=17, legenda_txt=None):
    f = F(MONO, tamanho)
    lh = int(tamanho * 1.32)
    max_linhas = (H - 200 - (90 if legenda_txt else 0)) // lh

    def quadro(n):
        img, d = base(titulo, secao)
        d.rounded_rectangle([40, 100, W - 40, H - 40 - (90 if legenda_txt else 0)], radius=10, fill=TERM_BG)
        for k, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
            d.ellipse([60 + k * 22, 114, 74 + k * 22, 128], fill=c)
        vis = ["PS C:\\Fase 2-SO> " + comando] + linhas[:n]
        vis = vis[-max_linhas:]
        y = 145
        for l in vis:
            cor = TERM_FG
            if l.startswith("PS "):
                cor = (126, 211, 33)
            elif "DESCARTADO" in l or l.strip().startswith("x "):
                cor = (255, 120, 120)
            elif l.strip().startswith("+ ") or l.startswith("OK"):
                cor = (140, 220, 160)
            elif l.strip().startswith("- "):
                cor = (255, 200, 120)
            d.text((64, y), l, font=f, fill=cor)
            y += lh
        if legenda_txt:
            legenda(d, legenda_txt, y=H - 85)
        return img

    passos = max(1, len(linhas))
    por = segundos_digitar / passos
    acum = 0.0
    for n in range(0, len(linhas) + 1):
        acum += por
        if acum >= 1 / FPS or n == len(linhas):
            emit(quadro(n), acum)
            acum = 0.0
    emit(quadro(len(linhas)), segundos_final)


def ler(arq):
    with open(os.path.join("resultados", arq), encoding="utf-8") as fh:
        return fh.read().rstrip("\n").split("\n")


terminal("Compilação e testes de consistência", "4. Execução",
         "javac -encoding UTF-8 -d bin src/simulador/*.java ; java -cp bin simulador.TesteMemoria",
         ler("saida_testes.txt"), 2, 7, tamanho=19,
         legenda_txt="O teste executa milhares de alocações/desalocações e verifica: segmentos contíguos, soma = 1.000 unidades, "
                     "nenhum par de buracos adjacentes (união sempre feita) e que nenhum processo é descartado havendo buraco suficiente.")

demo = ler("saida_demo.txt")
fim_ff = next(i for i, l in enumerate(demo) if "NEXT FIT" in l)
terminal("Modo demonstração: passo a passo", "4. Execução", "java -cp bin simulador.Main --demo 3",
         demo[:fim_ff], 6, 9, tamanho=18,
         legenda_txt="A cada segundo: dois processos chegam (+), um ou dois são removidos (−) e a lista encadeada é exibida "
                     "no formato [P id início tamanho] / [H início tamanho]. Ao remover, os buracos vizinhos são unidos.")

# =========================================================================== animação da memória
traces = {}
for a in ALGS:
    with open(os.path.join("resultados", f"trace_{a.replace(' ', '').lower()}.json"), encoding="utf-8") as fh:
        traces[a] = json.load(fh)["segundos"]

X0, X1 = 170, 1010
ESC = (X1 - X0) / 1000


def desenhar_memoria(d, y, a, mem, novos=(), removidos=None, altura=70, rotulo=True, mostrar_buracos=True):
    for ini, tam, pid in mem:
        x0, x1 = X0 + ini * ESC, X0 + (ini + tam) * ESC
        if pid:
            cor = escurecer(COR[a], 0.62) if pid in novos else COR[a]
        else:
            cor = LIVRE
        d.rectangle([x0, y, x1, y + altura], fill=cor)
        d.line([x1, y, x1, y + altura], fill="white", width=1)
        if not pid and mostrar_buracos and (x1 - x0) > 22:
            d.text(((x0 + x1) / 2, y + altura / 2), str(tam), font=F(SANS, 13), fill=INK2, anchor="mm")
    if removidos:
        for ini, tam in removidos:
            x0, x1 = X0 + ini * ESC, X0 + (ini + tam) * ESC
            d.rectangle([x0, y, x1, y + altura], fill=(255, 205, 210))
            d.line([x0, y, x1, y + altura], fill=RED, width=2)
            d.line([x0, y + altura, x1, y], fill=RED, width=2)
    d.rectangle([X0, y, X1, y + altura], outline=(190, 190, 190), width=1)
    if rotulo:
        d.text((X0 - 14, y + altura / 2), a, font=F(BOLD, 20), fill=INK, anchor="rm")


def quadro_animacao(t, fase):
    img, d = base("Simulação em execução — os 4 algoritmos lado a lado", "4. Execução")
    seg = {a: traces[a][t - 1] for a in ALGS}
    chegadas = [e for e in seg["First Fit"]["eventos"] if e["tipo"] in "AD"]
    d.text((60, 96), f"Segundo {t:3d} / 100", font=F(BOLD, 26), fill=NAVY)
    txt = "Chegam: " + "  ".join(f"P{e['id']} ({e['tam']} un.)" for e in chegadas)
    txt += "      Fase: " + ("alocação" if fase == 0 else "remoção")
    d.text((330, 101), txt, font=F(SANS, 21), fill=INK)
    # barra de progresso
    d.rectangle([60, 134, W - 60, 140], fill=LINE)
    d.rectangle([60, 134, 60 + (W - 120) * t / 100, 140], fill=NAVY)
    y = 160
    for a in ALGS:
        s = seg[a]
        evs = s["eventos"]
        if fase == 0:
            novos = {e["id"] for e in evs if e["tipo"] == "A"}
            desenhar_memoria(d, y, a, s["memAlocacao"], novos=novos)
        else:
            rem_ids = {e["id"] for e in evs if e["tipo"] == "R"}
            rem = [(i, tm) for i, tm, p in s["memAlocacao"] if p in rem_ids]
            desenhar_memoria(d, y, a, s["memAlocacao"], removidos=rem)
        # estatísticas
        alocs = s["alocados"]
        desc = s["descartados"]
        mem = s["memAlocacao"] if fase == 0 else s["mem"]
        ocup = sum(tm for _, tm, p in mem if p) / 10
        livres = [tm for _, tm, p in mem if not p]
        d.text((X1 + 16, y + 2), f"ocupação {ocup:.0f}%", font=F(SANS, 16), fill=INK)
        d.text((X1 + 16, y + 22), f"{len(livres)} buracos · maior {max(livres) if livres else 0}", font=F(SANS, 16), fill=INK2)
        d.text((X1 + 16, y + 42), f"alocados {alocs} · ", font=F(SANS, 16), fill=INK2)
        xx = X1 + 16 + d.textlength(f"alocados {alocs} · ", font=F(SANS, 16))
        d.text((xx, y + 42), f"descartados {desc}", font=F(BOLD if desc else SANS, 16), fill=RED if desc else INK2)
        if fase == 0:
            dsc = [e for e in evs if e["tipo"] == "D"]
            if dsc:
                d.text((X0, y + 74), "X  " + ", ".join(f"P{e['id']} ({e['tam']}) descartado" for e in dsc),
                       font=F(BOLD, 15), fill=RED)
            else:
                ex = ", ".join(f"P{e['id']} → end. {e['end']} ({e['exam']} blocos exam.)" for e in evs if e["tipo"] == "A")
                d.text((X0, y + 74), ex, font=F(SANS, 15), fill=INK2)
        else:
            rm = ", ".join(f"P{e['id']}" for e in evs if e["tipo"] == "R")
            d.text((X0, y + 74), f"removidos: {rm} (buracos vizinhos unidos)", font=F(SANS, 15), fill=INK2)
        y += 118
    # legenda de cores
    yl = H - 64
    itens = [((120, 120, 120), "processo"), ((60, 60, 60), "recém-alocado (mais escuro)"), (LIVRE, "buraco (nº = tamanho)"),
             ((255, 205, 210), "sendo removido")]
    x = 170
    for c, tx in itens:
        d.rectangle([x, yl, x + 22, yl + 16], fill=c, outline=(170, 170, 170))
        d.text((x + 30, yl - 1), tx, font=F(SANS, 16), fill=INK2)
        x += 60 + d.textlength(tx, font=F(SANS, 16))
    return img


img, d = base("Animação da memória", "4. Execução")
texto_bloco(d, 60, 130, "A seguir, a execução nº 1 dos quatro algoritmos é reproduzida segundo a segundo a partir dos "
            "registros gerados pelo próprio simulador. Os quatro recebem exatamente a mesma sequência de processos e "
            "de sorteios de remoção, portanto as diferenças vistas são causadas apenas pela estratégia de alocação.\n\n"
            "Observe: no começo os quatro são idênticos (a memória está vazia). À medida que a memória enche, os "
            "algoritmos escolhem buracos diferentes, a memória livre fica picotada em muitos buracos pequenos "
            "(fragmentação externa) e começam os descartes.", 26, 1160)
emit(img, 11)

for t in range(1, 101):
    dur = 0.75 if t <= 5 else (0.22 if t < 40 else 0.32)
    emit(quadro_animacao(t, 0), dur)
    emit(quadro_animacao(t, 1), dur * 0.8)
emit(quadro_animacao(100, 1), 5)

# --------------------------------------------- mesma requisição, escolhas diferentes
def escolher_momento():
    # procura um segundo em que os 4 algoritmos alocaram o 1º processo em endereços todos diferentes
    for t in range(55, 101):
        ends = []
        ok = True
        for a in ALGS:
            e = traces[a][t - 1]["eventos"][0]
            if e["tipo"] != "A":
                ok = False
                break
            ends.append(e["end"])
        if ok and len(set(ends)) == 4:
            return t
    return 70


tc = escolher_momento()
img, d = base("Mesma requisição, escolhas diferentes", "4. Execução")
p1 = traces["First Fit"][tc - 1]["eventos"][0]
d.text((60, 100), f"Segundo {tc}: chega P{p1['id']} com {p1['tam']} unidades. Antes da chegada, cada algoritmo tinha a sua memória:",
       font=F(SANS, 22), fill=INK)
y = 150
for a in ALGS:
    mem_antes = traces[a][tc - 2]["mem"]
    e = traces[a][tc - 1]["eventos"][0]
    desenhar_memoria(d, y, a, mem_antes, altura=58)
    alvo = next((i, tm) for i, tm, p in mem_antes if not p and i <= e["end"] < i + tm)
    x0, x1 = X0 + alvo[0] * ESC, X0 + (alvo[0] + alvo[1]) * ESC
    d.rectangle([x0 - 2, y - 4, x1 + 2, y + 62], outline=escurecer(COR[a], 0.7), width=4)
    d.polygon([((x0 + x1) / 2, y - 6), ((x0 + x1) / 2 - 9, y - 20), ((x0 + x1) / 2 + 9, y - 20)], fill=escurecer(COR[a], 0.7))
    d.text((X1 + 16, y + 6), f"escolheu o buraco de {alvo[1]}", font=F(BOLD, 16), fill=INK)
    d.text((X1 + 16, y + 28), f"end. {e['end']} · {e['exam']} blocos exam.", font=F(SANS, 16), fill=INK2)
    y += 112
legenda(d, "First Fit pega o primeiro buraco que cabe; Next Fit o primeiro a partir de onde parou; Best Fit o menor que cabe "
           "(sobra mínima); Worst Fit o maior (sobra máxima). Best/Worst examinam a lista inteira.", y=H - 80)
emit(img, 16)

# =========================================================================== 5. resultados
saida_sim = ler("saida_simulacao.txt")
terminal("Execução completa: 100 execuções × 4 algoritmos", "5. Resultados", "java -cp bin simulador.Main",
         saida_sim, 4, 16, tamanho=15,
         legenda_txt="Saída real do programa. Além da tabela, são gravados medias.csv, resultados_execucoes.csv, "
                     "series_temporais.csv e os registros usados na animação (pasta resultados/).")

med = {}
for r in csv.DictReader(open(os.path.join("resultados", "medias.csv"), encoding="utf-8")):
    med[(r["algoritmo"], r["metrica"])] = (float(r["media"]), float(r["desvio_padrao"]))

img, d = base("Médias de 100 execuções por algoritmo", "5. Resultados")
metricas = [("Processos alocados", 2, max), ("Processos descartados", 2, min), ("Taxa de sucesso (%)", 2, max),
            ("Ocupação média (%)", 2, max), ("Blocos livres (média)", 2, min), ("Maior bloco livre (média)", 1, max),
            ("Blocos examinados/tentativa", 2, min)]
cx = [60, 410, 615, 820, 1025]
y = 110
d.rectangle([50, y - 6, W - 50, y + 40], fill=(232, 238, 248))
d.text((cx[0], y + 17), "Métrica", font=F(BOLD, 20), fill=NAVY, anchor="lm")
for i, a in enumerate(ALGS):
    d.rectangle([cx[i + 1] + 85 - 50, y + 36, cx[i + 1] + 85 + 50, y + 40], fill=COR[a])
    d.text((cx[i + 1] + 85, y + 17), a, font=F(BOLD, 20), fill=NAVY, anchor="mm")
y += 52
for nome, casas, melhor in metricas:
    vals = [med[(a, nome)][0] for a in ALGS]
    mel = vals.index(melhor(vals))
    d.text((cx[0], y + 22), nome, font=F(SANS, 20), fill=INK, anchor="lm")
    for i, a in enumerate(ALGS):
        m, s = med[(a, nome)]
        txt = f"{m:.{casas}f} ± {s:.{casas}f}".replace(".", ",")
        if i == mel:
            d.rounded_rectangle([cx[i + 1] + 2, y + 2, cx[i + 1] + 168, y + 42], radius=6, fill=(226, 239, 218))
        d.text((cx[i + 1] + 85, y + 22), txt, font=F(BOLD if i == mel else SANS, 20), fill=INK, anchor="mm")
    d.line([50, y + 46, W - 50, y + 46], fill=LINE)
    y += 50
legenda(d, "Em verde, o melhor valor de cada métrica. Best Fit: maior sucesso e ocupação. Next Fit: busca mais barata. "
           "Worst Fit: mais descartes e menor ocupação.", y=H - 80)
emit(img, 18)

GRAF = os.path.join("relatorio", "graficos")


def slide_grafico(arq, titulo, texto, segundos, max_alt=470):
    img, d = base(titulo, "5. Resultados")
    g = Image.open(os.path.join(GRAF, arq)).convert("RGB")
    esc = min((W - 100) / g.width, max_alt / g.height)
    g = g.resize((int(g.width * esc), int(g.height * esc)), Image.LANCZOS)
    img.paste(g, ((W - g.width) // 2, 92))
    legenda(d, texto, y=H - 78)
    emit(img, segundos)


slide_grafico("painel_metricas.png", "Painel de métricas (média ± desvio padrão)",
              "Diferenças de sucesso pequenas (≈1,6 p.p. entre Best e Worst), mas consistentes: nas execuções pareadas o "
              "Best Fit descartou menos que o Worst Fit em 89 de 100 execuções.", 16, 480)
slide_grafico("serie_ocupacao.png", "Ocupação ao longo do tempo",
              "Fase 1 (até ~50 s): a memória enche quase linearmente e os 4 algoritmos são idênticos. Fase 2: saturação — "
              "Best Fit estabiliza em ~82%, First ~79%, Next ~78% e Worst Fit em apenas ~72%.", 14)
slide_grafico("serie_descartes.png", "Descartes acumulados",
              "Os descartes começam quando a memória satura (~45–50 s). O Worst Fit é o primeiro a descartar e termina "
              "com mais descartes; o Best Fit é o último e termina com menos.", 13)
slide_grafico("serie_maior_bloco.png", "Maior bloco livre ao longo do tempo",
              "First e Best Fit empilham processos no início e preservam o grande buraco do final; Next e Worst Fit espalham "
              "as alocações e o quebram cedo. Na saturação todos convergem para ~50 un. — o tamanho máximo de processo.", 15)
slide_grafico("serie_blocos_livres.png", "Quantidade de blocos livres (buracos)",
              "A memória livre fica dividida em ~13–14 buracos na saturação. O Best Fit mantém um pouco menos buracos "
              "porque os encaixes exatos/sobras pequenas eliminam buracos.", 12)
slide_grafico("barra_blocos_examinados.png", "Custo de busca",
              "Next Fit ≈ 9 blocos por tentativa (começa de onde parou). First Fit ≈ 19 (reexamina os buracos pequenos do "
              "início). Best e Worst ≈ 29: precisam ver a lista inteira.", 13)

# =========================================================================== 6. fragmentação e conclusões
slide_grafico("mapa_memoria_t100.png", "Fragmentação externa — memória ao final da execução 1",
              "Há memória livre suficiente (20–30%), mas dividida em muitos buracos de 25–60 unidades: um processo de 45–50 "
              "un. pode ser descartado mesmo com ~200 un. livres. Isso é fragmentação externa.", 16, 460)

slide("Fragmentação externa", "6. Discussão", [
    "Na saturação, 18% a 28% da memória (180–280 un.) está livre, mas espalhada em ~13 buracos cujo maior tem ≈ 50 un.",
    "Praticamente todos os descartes ocorrem por falta de espaço CONTÍGUO, não por falta de memória.",
    "Worst Fit agrava o problema: sempre quebra o maior buraco, eliminando as áreas onde processos grandes caberiam.",
    "Best Fit atenua: preserva os buracos grandes e gera sobras pequenas (aqui pouco prejudiciais, pois o mínimo é 10 un.).",
    "A união de buracos adjacentes reduz, mas não elimina a fragmentação: buracos separados por um processo ativo não se juntam.",
    "Soluções definitivas: compactação (cara) ou paginação (elimina a fragmentação externa).",
], 22, tamanho=23)

img, d = base("Vantagens e desvantagens", "6. Discussão")
linhas_vd = [
    ("First Fit", "simples; busca média; utilização próxima do Best Fit", "buracos pequenos acumulam no início da lista", "uso geral — melhor equilíbrio"),
    ("Next Fit", "busca mais barata (≈ ½ do First Fit)", "quebra o buraco grande final; utilização um pouco menor", "quando a velocidade de alocação é crítica"),
    ("Best Fit", "maior sucesso e ocupação; preserva buracos grandes", "percorre a lista inteira; pode gerar sobras inúteis", "memória escassa; cada recusa é cara"),
    ("Worst Fit", "sobras grandes e reaproveitáveis", "pior sucesso e ocupação; busca mais cara", "raramente; só com pedidos pequenos e uniformes"),
]
cab = ["", "Vantagens", "Desvantagens", "Mais adequado quando"]
colx = [60, 230, 580, 930]
y = 108
for i, c in enumerate(cab):
    d.text((colx[i], y), c, font=F(BOLD, 21), fill=NAVY)
y += 40
for a, v, dv, q in linhas_vd:
    d.rectangle([50, y - 8, 56, y + 104], fill=COR[a])
    d.text((colx[0] + 8, y + 40), a, font=F(BOLD, 21), fill=INK, anchor="lm")
    for k, tx in enumerate([v, dv, q]):
        yy = y
        for l in quebrar(tx, F(SANS, 19), 320, d):
            d.text((colx[k + 1], yy), l, font=F(SANS, 19), fill=INK)
            yy += 26
    y += 128
    d.line([50, y - 16, W - 50, y - 16], fill=LINE)
emit(img, 22)

slide("Considerações finais", "6. Conclusão", [
    "Best Fit:|melhor uso da memória (90,5% de sucesso, maior ocupação), ao custo da busca mais longa.",
    "First Fit:|melhor compromisso entre aproveitamento e custo de busca.",
    "Next Fit:|busca mais rápida, com perda pequena de aproveitamento.",
    "Worst Fit:|pior em sucesso e ocupação — fragmentar sempre o maior buraco prejudica pedidos grandes.",
    "Visão geral:|a escolha do algoritmo muda ~1–2 p.p. de sucesso, enquanto a fragmentação externa deixa 18–28% da memória inutilizável: o algoritmo atenua, mas não resolve o problema das partições variáveis — por isso os SOs modernos usam paginação.",
], 22, tamanho=24)

img, d = base()
d.rectangle([0, 0, W, H], fill=NAVY)
d.text((W // 2, 300), "Obrigado!", font=F(BOLD, 60), fill="white", anchor="mm")
d.text((W // 2, 380), "Código, resultados e relatório no repositório do projeto", font=F(SANS, 26), fill=(200, 215, 240), anchor="mm")
d.text((W // 2, 425), "github.com/LeonardoAraujoX/Simulador-de-Aloca-o-de-Mem-ria", font=F(MONO, 22), fill=(200, 215, 240), anchor="mm")
emit(img, 6)

writer.close()
print(f"Vídeo gerado: {SAIDA}  duração {total_frames / FPS:.1f} s ({total_frames / FPS / 60:.2f} min)")
