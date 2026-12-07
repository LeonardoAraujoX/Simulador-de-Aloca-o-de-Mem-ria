package simulador;

/** Worst Fit: percorre a lista inteira e escolhe o MAIOR buraco disponível. */
public class WorstFit extends AlgoritmoAlocacao {
    @Override
    public String getNome() { return "Worst Fit"; }

    @Override
    public Bloco buscar(Memoria memoria, int tamanho) {
        Bloco pior = null;
        for (Bloco b = memoria.getCabeca(); b != null; b = b.proximo) {
            blocosExaminados++;
            if (b.isLivre() && b.tamanho >= tamanho && (pior == null || b.tamanho > pior.tamanho)) {
                pior = b;
            }
        }
        return pior;
    }
}
