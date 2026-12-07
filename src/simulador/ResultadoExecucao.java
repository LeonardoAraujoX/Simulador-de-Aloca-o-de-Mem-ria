package simulador;

/** Métricas coletadas ao final de uma execução (100 segundos) de um algoritmo. */
public class ResultadoExecucao {
    public int processosGerados;
    public int processosAlocados;
    public int processosDescartados;
    public double taxaSucesso;              // % de processos alocados
    public double ocupacaoMedia;            // % médio de ocupação da memória (amostrado a cada segundo)
    public double blocosLivresMedio;        // quantidade média de blocos livres (buracos)
    public double maiorBlocoLivreMedio;     // tamanho médio do maior bloco livre
    public double blocosExaminadosPorTentativa;

    // séries temporais (valor ao fim de cada segundo) — usadas nos gráficos do relatório
    public double[] ocupacaoPorSegundo;
    public double[] blocosLivresPorSegundo;
    public double[] maiorLivrePorSegundo;
    public double[] descartesAcumuladosPorSegundo;
}
