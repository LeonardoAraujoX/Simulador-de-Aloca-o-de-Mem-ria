package simulador;

/** Processo com ID único e tamanho de alocação. */
public class Processo {
    private final int id;
    private final int tamanho;

    public Processo(int id, int tamanho) {
        this.id = id;
        this.tamanho = tamanho;
    }

    public int getId() { return id; }
    public int getTamanho() { return tamanho; }

    @Override
    public String toString() {
        return "P" + id + "(" + tamanho + ")";
    }
}
