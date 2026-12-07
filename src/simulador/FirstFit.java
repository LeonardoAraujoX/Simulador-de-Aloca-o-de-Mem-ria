package simulador;

/** First Fit: percorre a lista desde o início e usa o primeiro buraco grande o suficiente. */
public class FirstFit extends AlgoritmoAlocacao {
    @Override
    public String getNome() { return "First Fit"; }

    @Override
    public Bloco buscar(Memoria memoria, int tamanho) {
        for (Bloco b = memoria.getCabeca(); b != null; b = b.proximo) {
            blocosExaminados++;
            if (b.isLivre() && b.tamanho >= tamanho) return b;
        }
        return null;
    }
}
