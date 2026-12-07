package simulador;

import java.io.IOException;
import java.io.PrintStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.Locale;

/**
 * Ponto de entrada do simulador.
 *
 * Uso:
 *   java -cp bin simulador.Main                 -> 100 execuções de cada algoritmo, tabela + CSVs em resultados/
 *   java -cp bin simulador.Main --execucoes 50  -> altera o número de execuções
 *   java -cp bin simulador.Main --semente 42    -> altera a semente base (reprodutibilidade)
 *   java -cp bin simulador.Main --demo 5        -> mostra o passo a passo dos 5 primeiros segundos de cada algoritmo
 */
public class Main {
    public static void main(String[] args) throws IOException {
        int execucoes = 100;
        long sementeBase = 2026;
        int segundosDemo = 0;
        Path saida = Paths.get("resultados");

        for (int i = 0; i < args.length; i++) {
            switch (args[i]) {
                case "--execucoes" -> execucoes = Integer.parseInt(args[++i]);
                case "--semente" -> sementeBase = Long.parseLong(args[++i]);
                case "--demo" -> segundosDemo = Integer.parseInt(args[++i]);
                case "--saida" -> saida = Paths.get(args[++i]);
                default -> { System.err.println("Argumento desconhecido: " + args[i]); return; }
            }
        }
        PrintStream out = saidaConsole();

        if (segundosDemo > 0) {
            demonstracao(out, sementeBase, segundosDemo);
            return;
        }

        Files.createDirectories(saida);
        AlgoritmoAlocacao[] algoritmos = AlgoritmoAlocacao.todos();
        ResultadoExecucao[][] resultados = new ResultadoExecucao[algoritmos.length][execucoes];
        Simulador simulador = new Simulador();

        out.println("==============================================================");
        out.println("  SIMULADOR DE ALOCAÇÃO DE MEMÓRIA (lista encadeada)");
        out.printf("  Memória: %d unidades | %d s por execução | %d proc/s (10..50 un.)%n",
                Memoria.TAMANHO_TOTAL, Simulador.DURACAO_SEGUNDOS, Simulador.PROCESSOS_POR_SEGUNDO);
        out.printf("  Execuções por algoritmo: %d | semente base: %d%n", execucoes, sementeBase);
        out.println("==============================================================");

        for (int a = 0; a < algoritmos.length; a++) {
            long inicio = System.nanoTime();
            for (int e = 0; e < execucoes; e++) {
                long semente = sementeBase + e; // execução e usa a mesma semente em todos os algoritmos
                StringBuilder trace = (e == 0) ? new StringBuilder() : null;
                simulador.setTrace(trace);
                resultados[a][e] = simulador.executar(algoritmos[a], semente);
                if (trace != null) {
                    String arquivo = "trace_" + algoritmos[a].getNome().replace(" ", "").toLowerCase() + ".json";
                    Files.writeString(saida.resolve(arquivo), trace.toString(), StandardCharsets.UTF_8);
                }
            }
            out.printf("  %-10s concluído: %d execuções em %.1f ms%n", algoritmos[a].getNome(), execucoes,
                    (System.nanoTime() - inicio) / 1e6);
        }

        imprimirTabela(out, algoritmos, resultados);
        salvarCsvs(saida, algoritmos, resultados);
        out.println("\nArquivos gerados em: " + saida.toAbsolutePath());
    }

    /** No terminal usa a codificação do console; redirecionado para arquivo/pipe usa UTF-8 (acentos corretos). */
    static PrintStream saidaConsole() {
        return System.console() != null ? System.out : new PrintStream(System.out, true, StandardCharsets.UTF_8);
    }

    // ------------------------------------------------------------------------------------------

    private static final String[] NOMES_METRICAS = {
            "Processos alocados", "Processos descartados", "Taxa de sucesso (%)", "Ocupação média (%)",
            "Blocos livres (média)", "Maior bloco livre (média)", "Blocos examinados/tentativa" };

    private static double metrica(ResultadoExecucao r, int m) {
        return switch (m) {
            case 0 -> r.processosAlocados;
            case 1 -> r.processosDescartados;
            case 2 -> r.taxaSucesso;
            case 3 -> r.ocupacaoMedia;
            case 4 -> r.blocosLivresMedio;
            case 5 -> r.maiorBlocoLivreMedio;
            default -> r.blocosExaminadosPorTentativa;
        };
    }

    private static double media(ResultadoExecucao[] rs, int m) {
        double s = 0;
        for (ResultadoExecucao r : rs) s += metrica(r, m);
        return s / rs.length;
    }

    private static double desvio(ResultadoExecucao[] rs, int m) {
        double med = media(rs, m), s = 0;
        for (ResultadoExecucao r : rs) s += Math.pow(metrica(r, m) - med, 2);
        return rs.length > 1 ? Math.sqrt(s / (rs.length - 1)) : 0;
    }

    private static void imprimirTabela(PrintStream out, AlgoritmoAlocacao[] algs, ResultadoExecucao[][] res) {
        out.printf("%nMÉDIAS DE %d EXECUÇÕES (± desvio padrão)%n", res[0].length);
        StringBuilder linha = new StringBuilder(String.format("%-29s", "Métrica"));
        for (AlgoritmoAlocacao a : algs) linha.append(String.format("| %-17s", a.getNome()));
        out.println(linha);
        out.println("-".repeat(linha.length()));
        for (int m = 0; m < NOMES_METRICAS.length; m++) {
            StringBuilder l = new StringBuilder(String.format("%-29s", NOMES_METRICAS[m]));
            for (int a = 0; a < algs.length; a++) {
                l.append(String.format(Locale.of("pt", "BR"), "| %7.2f ± %-7.2f", media(res[a], m), desvio(res[a], m)));
            }
            out.println(l);
        }
    }

    private static void salvarCsvs(Path saida, AlgoritmoAlocacao[] algs, ResultadoExecucao[][] res) throws IOException {
        // médias e desvios
        StringBuilder medias = new StringBuilder("algoritmo,metrica,media,desvio_padrao\n");
        for (int a = 0; a < algs.length; a++)
            for (int m = 0; m < NOMES_METRICAS.length; m++)
                medias.append(String.format(Locale.US, "%s,%s,%.4f,%.4f%n", algs[a].getNome(), NOMES_METRICAS[m],
                        media(res[a], m), desvio(res[a], m)));
        Files.writeString(saida.resolve("medias.csv"), medias.toString(), StandardCharsets.UTF_8);

        // valores de cada execução
        StringBuilder exec = new StringBuilder("algoritmo,execucao,alocados,descartados,taxa_sucesso,ocupacao_media,"
                + "blocos_livres_medio,maior_bloco_livre_medio,blocos_examinados_por_tentativa\n");
        for (int a = 0; a < algs.length; a++)
            for (int e = 0; e < res[a].length; e++) {
                ResultadoExecucao r = res[a][e];
                exec.append(String.format(Locale.US, "%s,%d,%d,%d,%.4f,%.4f,%.4f,%.4f,%.4f%n", algs[a].getNome(), e + 1,
                        r.processosAlocados, r.processosDescartados, r.taxaSucesso, r.ocupacaoMedia,
                        r.blocosLivresMedio, r.maiorBlocoLivreMedio, r.blocosExaminadosPorTentativa));
            }
        Files.writeString(saida.resolve("resultados_execucoes.csv"), exec.toString(), StandardCharsets.UTF_8);

        // séries temporais médias (por segundo)
        StringBuilder serie = new StringBuilder("algoritmo,segundo,ocupacao,blocos_livres,maior_bloco_livre,descartes_acumulados\n");
        for (int a = 0; a < algs.length; a++)
            for (int t = 0; t < Simulador.DURACAO_SEGUNDOS; t++) {
                double o = 0, l = 0, g = 0, d = 0;
                for (ResultadoExecucao r : res[a]) {
                    o += r.ocupacaoPorSegundo[t]; l += r.blocosLivresPorSegundo[t];
                    g += r.maiorLivrePorSegundo[t]; d += r.descartesAcumuladosPorSegundo[t];
                }
                int n = res[a].length;
                serie.append(String.format(Locale.US, "%s,%d,%.4f,%.4f,%.4f,%.4f%n", algs[a].getNome(), t + 1,
                        o / n, l / n, g / n, d / n));
            }
        Files.writeString(saida.resolve("series_temporais.csv"), serie.toString(), StandardCharsets.UTF_8);
    }

    private static void demonstracao(PrintStream out, long semente, int segundos) {
        Simulador simulador = new Simulador();
        simulador.setLog(out, segundos);
        for (AlgoritmoAlocacao alg : AlgoritmoAlocacao.todos()) {
            out.println("\n##############  " + alg.getNome().toUpperCase() + "  ##############");
            simulador.executar(alg, semente);
        }
    }
}
