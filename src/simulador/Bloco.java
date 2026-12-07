package simulador;

/**
 * Nó da lista encadeada que representa a memória.
 * Cada nó é um segmento contíguo: livre (buraco, "H") ou ocupado por um processo ("P").
 */
public class Bloco {
    int inicio;          // endereço inicial do segmento
    int tamanho;         // tamanho do segmento em unidades
    Processo processo;   // null quando o bloco está livre
    Bloco proximo;       // próximo segmento na lista
    Bloco anterior;      // segmento anterior (lista duplamente encadeada facilita a união)
    Bloco absorvidoPor;  // != null quando este nó foi removido da lista por uma união de buracos

    public Bloco(int inicio, int tamanho, Processo processo) {
        this.inicio = inicio;
        this.tamanho = tamanho;
        this.processo = processo;
    }

    public boolean isLivre() {
        return processo == null;
    }

    public int getInicio() { return inicio; }
    public int getTamanho() { return tamanho; }
    public int getFim() { return inicio + tamanho; }
    public Processo getProcesso() { return processo; }
    public Bloco getProximo() { return proximo; }

    @Override
    public String toString() {
        return (isLivre() ? "[H " : "[P" + processo.getId() + " ") + inicio + " " + tamanho + "]";
    }
}
