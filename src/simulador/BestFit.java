package simulador;

/** Best Fit: percorre a lista inteira e escolhe o MENOR buraco que comporta o processo. */
public class BestFit extends AlgoritmoAlocacao {
    @Override
    public String getNome() { return "Best Fit"; }

    @Override
    public Bloco buscar(Memoria memoria, int tamanho) {
        Bloco melhor = null;
        for (Bloco b = memoria.getCabeca(); b != null; b = b.proximo) {
            blocosExaminados++;
            if (b.isLivre() && b.tamanho >= tamanho && (melhor == null || b.tamanho < melhor.tamanho)) {
                melhor = b;
                if (b.tamanho == tamanho) break; // encaixe perfeito: não existe opção melhor
            }
        }
        return melhor;
    }
}
