package simulador;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/**
 * Testes automáticos do simulador. Uso: java -cp bin simulador.TesteMemoria
 *
 *  1. Lista encadeada: após milhares de operações aleatórias, os segmentos são contíguos,
 *     cobrem as 1000 unidades, os ponteiros "anterior" são consistentes e nunca existem
 *     dois buracos adjacentes (a união sempre ocorre).
 *  2. Algoritmos: cada escolha é comparada com uma implementação de referência independente,
 *     feita só com endereços (sem usar a lista nem o ponteiro do Next Fit).
 *  3. Descarte: um processo só é descartado quando nenhum buraco comporta o tamanho.
 *  4. Simulação: 200 processos por execução, IDs únicos e incrementais, tamanhos em [10, 50],
 *     alocados + descartados = gerados, métricas dentro dos limites e reprodutibilidade.
 *  5. Casos fixos dos quatro casos de união e de uma escolha conhecida de cada algoritmo.
 */
public class TesteMemoria {
    private static final java.io.PrintStream OUT = Main.saidaConsole();
    private static int verificacoes = 0;

    public static void main(String[] args) {
        testeCasosFixosUniao();
        testeEscolhaConhecida();
        for (AlgoritmoAlocacao alg : AlgoritmoAlocacao.todos()) {
            testeAleatorio(alg);
            OUT.println("OK  " + alg.getNome() + " (lista consistente e escolhas iguais à referência)");
        }
        testeSimulacao();
        OUT.println("Todos os testes passaram (" + verificacoes + " verificações).");
    }

    // ------------------------------------------------------------------------------------ 1/2/3

    private static void testeAleatorio(AlgoritmoAlocacao alg) {
        Random rnd = new Random(1);
        for (int exec = 0; exec < 40; exec++) {
            alg.reiniciar();
            Memoria m = new Memoria();
            GeradorDeProcessos g = new GeradorDeProcessos(exec);
            List<Processo> alocados = new ArrayList<>();
            int fimUltimaAlocacao = 0; // usado pela referência do Next Fit
            for (int op = 0; op < 500; op++) {
                if (rnd.nextInt(3) < 2) {
                    Processo p = g.gerar();
                    checar(p.getTamanho() >= 10 && p.getTamanho() <= 50, "tamanho fora do intervalo");
                    int esperado = referencia(alg, m, p.getTamanho(), fimUltimaAlocacao);
                    Bloco b = alg.buscar(m, p.getTamanho());
                    int obtido = (b == null) ? -1 : b.inicio;
                    checar(obtido == esperado, alg.getNome() + ": escolheu " + obtido + ", referência " + esperado
                            + " para tamanho " + p.getTamanho() + " em " + m);
                    if (b != null) {
                        m.alocar(b, p);
                        alg.aposAlocacao(m, b);
                        alocados.add(p);
                        fimUltimaAlocacao = b.inicio + b.tamanho;
                    } else {
                        checar(m.getMaiorBlocoLivre() < p.getTamanho(), alg.getNome() + " descartou havendo espaço");
                    }
                } else if (!alocados.isEmpty()) {
                    m.desalocar(alocados.remove(rnd.nextInt(alocados.size())));
                }
                verificarLista(m);
                checar(m.getOcupado() == alocados.stream().mapToInt(Processo::getTamanho).sum(), "ocupação incorreta");
            }
        }
    }

    /** Endereço inicial do buraco que o algoritmo deveria escolher (-1 = descarte), calculado só por endereços. */
    private static int referencia(AlgoritmoAlocacao alg, Memoria m, int tam, int fimUltima) {
        List<int[]> buracos = new ArrayList<>(); // {inicio, tamanho} em ordem de endereço
        for (Bloco b : m.getBlocos()) if (b.isLivre()) buracos.add(new int[] { b.inicio, b.tamanho });
        int escolhido = -1, melhorTam = 0;
        switch (alg.getNome()) {
            case "First Fit" -> {
                for (int[] h : buracos) if (h[1] >= tam) return h[0];
            }
            case "Best Fit" -> {
                for (int[] h : buracos)
                    if (h[1] >= tam && (escolhido < 0 || h[1] < melhorTam)) { escolhido = h[0]; melhorTam = h[1]; }
            }
            case "Worst Fit" -> {
                for (int[] h : buracos)
                    if (h[1] >= tam && (escolhido < 0 || h[1] > melhorTam)) { escolhido = h[0]; melhorTam = h[1]; }
            }
            case "Next Fit" -> {
                // começa no segmento que contém o endereço onde a última alocação terminou e dá a volta
                int partida = (fimUltima >= m.getTamanhoTotal()) ? 0 : fimUltima;
                int[] inicioSegmento = null;
                for (Bloco b : m.getBlocos()) if (b.inicio <= partida && partida < b.inicio + b.tamanho) inicioSegmento = new int[] { b.inicio };
                int s = inicioSegmento[0];
                for (int[] h : buracos) if (h[0] >= s && h[1] >= tam) return h[0];
                for (int[] h : buracos) if (h[0] < s && h[1] >= tam) return h[0];
            }
            default -> throw new IllegalStateException();
        }
        return escolhido;
    }

    private static void verificarLista(Memoria m) {
        int esperado = 0;
        Bloco ant = null;
        for (Bloco b = m.getCabeca(); b != null; b = b.proximo) {
            checar(b.inicio == esperado, "segmentos não contíguos: " + m);
            checar(b.tamanho > 0, "bloco de tamanho inválido");
            checar(b.anterior == ant, "ponteiro 'anterior' inconsistente");
            checar(!(ant != null && ant.isLivre() && b.isLivre()), "buracos adjacentes não unidos: " + m);
            esperado += b.tamanho;
            ant = b;
        }
        checar(esperado == m.getTamanhoTotal(), "tamanho total incorreto");
    }

    // ------------------------------------------------------------------------------------ 4

    private static void testeSimulacao() {
        Simulador sim = new Simulador();
        for (AlgoritmoAlocacao alg : AlgoritmoAlocacao.todos()) {
            for (long semente = 0; semente < 100; semente++) {
                ResultadoExecucao r = sim.executar(alg, semente);
                checar(r.processosGerados == 200, "deveriam ser gerados 200 processos (2 por segundo x 100 s)");
                checar(r.processosAlocados + r.processosDescartados == r.processosGerados, "alocados + descartados != gerados");
                checar(Math.abs(r.taxaSucesso - 100.0 * r.processosAlocados / 200) < 1e-9, "taxa de sucesso incorreta");
                checar(r.ocupacaoMedia >= 0 && r.ocupacaoMedia <= 100, "ocupação fora de [0, 100]");
                checar(r.maiorBlocoLivreMedio >= 0 && r.maiorBlocoLivreMedio <= 1000, "maior bloco fora de [0, 1000]");
                checar(r.blocosExaminadosPorTentativa >= 1, "toda tentativa examina pelo menos 1 bloco");
                ResultadoExecucao r2 = sim.executar(alg, semente);
                checar(r2.processosAlocados == r.processosAlocados && r2.ocupacaoMedia == r.ocupacaoMedia,
                        "mesma semente deveria reproduzir o mesmo resultado");
            }
        }
        // IDs únicos e incrementais
        GeradorDeProcessos g = new GeradorDeProcessos(5);
        for (int i = 1; i <= 1000; i++) checar(g.gerar().getId() == i, "IDs devem ser 1, 2, 3, ...");
        // remoção: 1 ou 2 por segundo, respeitando a quantidade disponível (conferido pelo trace)
        StringBuilder tr = new StringBuilder();
        sim.setTrace(tr);
        sim.executar(new FirstFit(), 2026);
        sim.setTrace(null);
        String[] segundos = tr.toString().split("\\{\"t\":");
        for (int i = 1; i < segundos.length; i++) {
            int rem = contar(segundos[i], "\"tipo\":\"R\""), aloc = contar(segundos[i], "\"tipo\":\"A\""), desc = contar(segundos[i], "\"tipo\":\"D\"");
            checar(aloc + desc == 2, "devem chegar exatamente 2 processos por segundo");
            checar(rem >= 1 && rem <= 2, "devem ser removidos 1 ou 2 processos por segundo");
        }
        checar(segundos.length - 1 == 100, "a simulação deve durar 100 segundos");
        OUT.println("OK  Simulação (200 processos/execução, 2 chegadas e 1-2 remoções por segundo, 100 s, reprodutível)");
    }

    private static int contar(String s, String alvo) {
        int n = 0;
        for (int i = s.indexOf(alvo); i >= 0; i = s.indexOf(alvo, i + 1)) n++;
        return n;
    }

    // ------------------------------------------------------------------------------------ 5

    private static void testeCasosFixosUniao() {
        // memória: P1[0,10] P2[10,10] P3[20,10] P4[30,10] P5[40,10] H[50,950]
        Memoria m = new Memoria();
        FirstFit ff = new FirstFit();
        Processo[] p = new Processo[6];
        for (int i = 1; i <= 5; i++) { p[i] = new Processo(i, 10); m.alocar(ff.buscar(m, 10), p[i]); }
        checar(m.toString().equals("[P1 0 10] -> [P2 10 10] -> [P3 20 10] -> [P4 30 10] -> [P5 40 10] -> [H 50 950]"), "alocação inicial: " + m);
        m.desalocar(p[2]); // ocupado | X | ocupado
        checar(m.toString().equals("[P1 0 10] -> [H 10 10] -> [P3 20 10] -> [P4 30 10] -> [P5 40 10] -> [H 50 950]"), "caso 1: " + m);
        m.desalocar(p[3]); // livre | X | ocupado
        checar(m.toString().equals("[P1 0 10] -> [H 10 20] -> [P4 30 10] -> [P5 40 10] -> [H 50 950]"), "caso 2: " + m);
        m.desalocar(p[1]); // (início) | X | livre
        checar(m.toString().equals("[H 0 30] -> [P4 30 10] -> [P5 40 10] -> [H 50 950]"), "caso 3: " + m);
        m.desalocar(p[5]); // ocupado | X | livre
        checar(m.toString().equals("[H 0 30] -> [P4 30 10] -> [H 40 960]"), "caso 3b: " + m);
        m.desalocar(p[4]); // livre | X | livre
        checar(m.toString().equals("[H 0 1000]"), "caso 4: " + m);
        OUT.println("OK  União de buracos (4 casos)");
    }

    private static void testeEscolhaConhecida() {
        // buracos: [0,30] [40,15] [65,20] [95,905]; pedido de 14 unidades
        int[][] esperado = { { 0 }, { 0 }, { 40 }, { 95 } }; // First, Next (do início), Best, Worst
        AlgoritmoAlocacao[] algs = AlgoritmoAlocacao.todos();
        for (int a = 0; a < algs.length; a++) {
            Memoria m = montar();
            algs[a].reiniciar();
            Bloco b = algs[a].buscar(m, 14);
            checar(b != null && b.inicio == esperado[a][0], algs[a].getNome() + " escolheu " + (b == null ? "nada" : b.inicio));
        }
        // Next Fit continua de onde parou: após alocar em 0, o próximo pedido de 14 vai para 14 (sobra do mesmo buraco)
        Memoria m = montar();
        NextFit nf = new NextFit();
        Bloco b = nf.buscar(m, 14); m.alocar(b, new Processo(90, 14)); nf.aposAlocacao(m, b);
        b = nf.buscar(m, 14);
        checar(b.inicio == 14, "Next Fit deveria continuar em 14, escolheu " + b.inicio);
        b = nf.buscar(m, 16); // sobra em 14 tem 16 -> cabe
        m.alocar(b, new Processo(91, 16)); nf.aposAlocacao(m, b);
        b = nf.buscar(m, 18); // deve pular [40,15] e ir para [65,20]
        checar(b.inicio == 65, "Next Fit deveria escolher 65, escolheu " + b.inicio);
        // descarte: pedido maior que qualquer buraco
        Memoria cheia = new Memoria();
        FirstFit ff = new FirstFit();
        for (int i = 0; i < 20; i++) cheia.alocar(ff.buscar(cheia, 50), new Processo(i, 50));
        for (AlgoritmoAlocacao a : algs) { a.reiniciar(); checar(a.buscar(cheia, 10) == null, a.getNome() + " deveria descartar"); }
        OUT.println("OK  Escolhas conhecidas de cada algoritmo e descarte com memória cheia");
    }

    /** Memória com buracos em [0,30] [40,15] [65,20] [95,905]. */
    private static Memoria montar() {
        Memoria m = new Memoria();
        FirstFit ff = new FirstFit();
        int[][] segs = { { 30, 0 }, { 10, 1 }, { 15, 0 }, { 10, 1 }, { 20, 0 }, { 10, 1 } };
        List<Processo> liberar = new ArrayList<>();
        int id = 100;
        for (int[] s : segs) {
            Processo p = new Processo(id++, s[0]);
            m.alocar(ff.buscar(m, s[0]), p);
            if (s[1] == 0) liberar.add(p);
        }
        for (Processo p : liberar) m.desalocar(p);
        return m;
    }

    private static void checar(boolean condicao, String mensagem) {
        verificacoes++;
        if (!condicao) throw new AssertionError(mensagem);
    }
}
