package simulador;

import java.io.PrintStream;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/**
 * Executa uma simulação de 100 segundos para um algoritmo:
 *  - a cada segundo, 2 processos novos são gerados e submetidos à alocação;
 *  - em seguida, 1 ou 2 processos alocados (escolhidos aleatoriamente) são removidos;
 *  - ao fim de cada segundo, o estado da memória é amostrado para as métricas.
 */
public class Simulador {
    public static final int DURACAO_SEGUNDOS = 100;
    public static final int PROCESSOS_POR_SEGUNDO = 2;

    private PrintStream log;            // se != null, imprime o passo a passo (modo demonstração)
    private int segundosLog = DURACAO_SEGUNDOS;
    private StringBuilder trace;        // se != null, grava o estado da memória em JSON (animação)

    public void setLog(PrintStream log, int segundos) { this.log = log; this.segundosLog = segundos; }
    public void setTrace(StringBuilder trace) { this.trace = trace; }

    public ResultadoExecucao executar(AlgoritmoAlocacao algoritmo, long semente) {
        algoritmo.reiniciar();
        Memoria memoria = new Memoria();
        // mesmas sementes para todos os algoritmos => mesma sequência de processos e de sorteios
        GeradorDeProcessos gerador = new GeradorDeProcessos(semente);
        Random sorteioRemocao = new Random(semente * 7919 + 13);

        List<Processo> alocados = new ArrayList<>();
        ResultadoExecucao r = new ResultadoExecucao();
        r.ocupacaoPorSegundo = new double[DURACAO_SEGUNDOS];
        r.blocosLivresPorSegundo = new double[DURACAO_SEGUNDOS];
        r.maiorLivrePorSegundo = new double[DURACAO_SEGUNDOS];
        r.descartesAcumuladosPorSegundo = new double[DURACAO_SEGUNDOS];

        double somaOcupacao = 0, somaBlocosLivres = 0, somaMaiorLivre = 0;
        if (trace != null) trace.append("{\"algoritmo\":\"").append(algoritmo.getNome()).append("\",\"segundos\":[");

        for (int t = 1; t <= DURACAO_SEGUNDOS; t++) {
            boolean imprimir = log != null && t <= segundosLog;
            if (imprimir) log.printf("%n--- %s | segundo %d ---%n", algoritmo.getNome(), t);
            List<String> eventos = new ArrayList<>();

            // 1) chegada de dois novos processos
            for (int i = 0; i < PROCESSOS_POR_SEGUNDO; i++) {
                Processo p = gerador.gerar();
                r.processosGerados++;
                long antes = algoritmo.getBlocosExaminados();
                Bloco bloco = algoritmo.buscar(memoria, p.getTamanho());
                long examinados = algoritmo.getBlocosExaminados() - antes;
                if (bloco != null) {
                    int endereco = bloco.inicio;
                    memoria.alocar(bloco, p);
                    algoritmo.aposAlocacao(memoria, bloco);
                    alocados.add(p);
                    r.processosAlocados++;
                    eventos.add("{\"tipo\":\"A\",\"id\":" + p.getId() + ",\"tam\":" + p.getTamanho() + ",\"end\":" + endereco + ",\"exam\":" + examinados + "}");
                    if (imprimir) log.printf("  + %s alocado no endereço %d (%d blocos examinados)%n", p, endereco, examinados);
                } else {
                    r.processosDescartados++;
                    eventos.add("{\"tipo\":\"D\",\"id\":" + p.getId() + ",\"tam\":" + p.getTamanho() + ",\"exam\":" + examinados + "}");
                    if (imprimir) log.printf("  x %s DESCARTADO: nenhum buraco contíguo >= %d (%d blocos examinados)%n", p, p.getTamanho(), examinados);
                }
            }
            String memAposAlocacao = trace != null ? memoria.toJson() : null;

            // 2) remoção de 1 ou 2 processos aleatórios (respeitando quantos existem)
            int remover = Math.min(1 + sorteioRemocao.nextInt(2), alocados.size());
            for (int i = 0; i < remover; i++) {
                Processo p = alocados.remove(sorteioRemocao.nextInt(alocados.size()));
                memoria.desalocar(p);
                eventos.add("{\"tipo\":\"R\",\"id\":" + p.getId() + ",\"tam\":" + p.getTamanho() + "}");
                if (imprimir) log.printf("  - %s removido (buracos adjacentes unidos)%n", p);
            }

            // 3) amostragem das métricas ao fim do segundo
            double ocup = memoria.getPercentualOcupacao();
            int livres = memoria.getQuantidadeBlocosLivres();
            int maior = memoria.getMaiorBlocoLivre();
            somaOcupacao += ocup;
            somaBlocosLivres += livres;
            somaMaiorLivre += maior;
            r.ocupacaoPorSegundo[t - 1] = ocup;
            r.blocosLivresPorSegundo[t - 1] = livres;
            r.maiorLivrePorSegundo[t - 1] = maior;
            r.descartesAcumuladosPorSegundo[t - 1] = r.processosDescartados;

            if (imprimir) {
                log.printf("  Memória: %s%n", memoria);
                log.printf("  Ocupação %.1f%% | buracos %d | maior buraco %d%n", ocup, livres, maior);
            }
            if (trace != null) {
                if (t > 1) trace.append(",");
                trace.append("{\"t\":").append(t)
                     .append(",\"eventos\":").append(eventos)
                     .append(",\"memAlocacao\":").append(memAposAlocacao)
                     .append(",\"mem\":").append(memoria.toJson())
                     .append(",\"ocup\":").append(String.format(java.util.Locale.US, "%.1f", ocup))
                     .append(",\"livres\":").append(livres)
                     .append(",\"maior\":").append(maior)
                     .append(",\"alocados\":").append(r.processosAlocados)
                     .append(",\"descartados\":").append(r.processosDescartados).append("}");
            }
        }
        if (trace != null) trace.append("]}");

        r.taxaSucesso = 100.0 * r.processosAlocados / r.processosGerados;
        r.ocupacaoMedia = somaOcupacao / DURACAO_SEGUNDOS;
        r.blocosLivresMedio = somaBlocosLivres / DURACAO_SEGUNDOS;
        r.maiorBlocoLivreMedio = somaMaiorLivre / DURACAO_SEGUNDOS;
        r.blocosExaminadosPorTentativa = (double) algoritmo.getBlocosExaminados() / r.processosGerados;
        return r;
    }
}
