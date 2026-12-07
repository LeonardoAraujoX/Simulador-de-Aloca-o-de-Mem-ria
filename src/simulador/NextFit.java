package simulador;

/**
 * Next Fit: igual ao First Fit, mas a busca começa do ponto onde a última alocação
 * terminou, percorrendo a lista de forma circular.
 */
public class NextFit extends AlgoritmoAlocacao {
    private Bloco ponteiro; // nó onde a próxima busca começa

    @Override
    public String getNome() { return "Next Fit"; }

    @Override
    public void reiniciar() {
        super.reiniciar();
        ponteiro = null;
    }

    @Override
    public Bloco buscar(Memoria memoria, int tamanho) {
        Bloco inicio = ponteiroValido(memoria);
        Bloco b = inicio;
        do {
            blocosExaminados++;
            if (b.isLivre() && b.tamanho >= tamanho) return b;
            b = (b.proximo != null) ? b.proximo : memoria.getCabeca(); // volta circular
        } while (b != inicio);
        return null;
    }

    @Override
    public void aposAlocacao(Memoria memoria, Bloco alocado) {
        // a próxima busca começa logo após o bloco recém-alocado (normalmente a sobra do buraco)
        ponteiro = (alocado.proximo != null) ? alocado.proximo : memoria.getCabeca();
    }

    /** Se o nó apontado foi absorvido por uma união de buracos, segue para o nó que o absorveu. */
    private Bloco ponteiroValido(Memoria memoria) {
        if (ponteiro == null) return memoria.getCabeca();
        while (ponteiro.absorvidoPor != null) ponteiro = ponteiro.absorvidoPor;
        return ponteiro;
    }
}
