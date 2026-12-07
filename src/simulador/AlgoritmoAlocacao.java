package simulador;

/**
 * Estratégia de escolha do bloco livre onde um processo será alocado.
 * Cada nó da lista visitado durante a busca conta como um "bloco examinado".
 */
public abstract class AlgoritmoAlocacao {
    protected long blocosExaminados;

    public abstract String getNome();

    /** Retorna o bloco livre escolhido, ou null se não houver bloco contíguo suficiente. */
    public abstract Bloco buscar(Memoria memoria, int tamanho);

    /** Chamado após uma alocação bem-sucedida (usado pelo Next Fit). */
    public void aposAlocacao(Memoria memoria, Bloco alocado) { }

    /** Prepara o algoritmo para uma nova execução com memória vazia. */
    public void reiniciar() {
        blocosExaminados = 0;
    }

    public long getBlocosExaminados() { return blocosExaminados; }

    public static AlgoritmoAlocacao[] todos() {
        return new AlgoritmoAlocacao[] { new FirstFit(), new NextFit(), new BestFit(), new WorstFit() };
    }
}
