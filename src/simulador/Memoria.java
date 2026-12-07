package simulador;

import java.util.ArrayList;
import java.util.List;

/**
 * Memória representada por uma lista encadeada de segmentos (livres ou ocupados),
 * ordenada por endereço, como apresentado em sala de aula.
 */
public class Memoria {
    public static final int TAMANHO_TOTAL = 1000;

    private final int tamanhoTotal;
    private Bloco cabeca;

    public Memoria() {
        this(TAMANHO_TOTAL);
    }

    public Memoria(int tamanhoTotal) {
        this.tamanhoTotal = tamanhoTotal;
        this.cabeca = new Bloco(0, tamanhoTotal, null); // começa com um único buraco
    }

    public Bloco getCabeca() { return cabeca; }
    public int getTamanhoTotal() { return tamanhoTotal; }

    /**
     * Aloca o processo no bloco livre escolhido pelo algoritmo.
     * O processo ocupa o início do bloco; a sobra (se houver) vira um novo bloco livre.
     */
    public Bloco alocar(Bloco livre, Processo p) {
        if (livre == null || !livre.isLivre() || livre.tamanho < p.getTamanho()) {
            throw new IllegalArgumentException("Bloco inválido para alocação");
        }
        int sobra = livre.tamanho - p.getTamanho();
        if (sobra > 0) {
            Bloco resto = new Bloco(livre.inicio + p.getTamanho(), sobra, null);
            resto.proximo = livre.proximo;
            resto.anterior = livre;
            if (livre.proximo != null) livre.proximo.anterior = resto;
            livre.proximo = resto;
        }
        livre.tamanho = p.getTamanho();
        livre.processo = p;
        return livre;
    }

    /**
     * Desaloca o processo e une o bloco liberado aos vizinhos livres (anterior e/ou próximo).
     * Retorna o bloco livre resultante.
     */
    public Bloco desalocar(Processo p) {
        Bloco b = cabeca;
        while (b != null && b.processo != p) b = b.proximo;
        if (b == null) throw new IllegalArgumentException("Processo não está na memória: " + p);

        b.processo = null;

        // união com o próximo bloco livre
        if (b.proximo != null && b.proximo.isLivre()) {
            Bloco prox = b.proximo;
            b.tamanho += prox.tamanho;
            b.proximo = prox.proximo;
            if (prox.proximo != null) prox.proximo.anterior = b;
            prox.absorvidoPor = b;
        }
        // união com o bloco livre anterior
        if (b.anterior != null && b.anterior.isLivre()) {
            Bloco ant = b.anterior;
            ant.tamanho += b.tamanho;
            ant.proximo = b.proximo;
            if (b.proximo != null) b.proximo.anterior = ant;
            b.absorvidoPor = ant;
            b = ant;
        }
        return b;
    }

    // ---------------------- métricas instantâneas ----------------------

    public int getOcupado() {
        int total = 0;
        for (Bloco b = cabeca; b != null; b = b.proximo) if (!b.isLivre()) total += b.tamanho;
        return total;
    }

    public double getPercentualOcupacao() {
        return 100.0 * getOcupado() / tamanhoTotal;
    }

    public int getQuantidadeBlocosLivres() {
        int n = 0;
        for (Bloco b = cabeca; b != null; b = b.proximo) if (b.isLivre()) n++;
        return n;
    }

    public int getMaiorBlocoLivre() {
        int maior = 0;
        for (Bloco b = cabeca; b != null; b = b.proximo) if (b.isLivre() && b.tamanho > maior) maior = b.tamanho;
        return maior;
    }

    public int getQuantidadeBlocos() {
        int n = 0;
        for (Bloco b = cabeca; b != null; b = b.proximo) n++;
        return n;
    }

    public List<Bloco> getBlocos() {
        List<Bloco> lista = new ArrayList<>();
        for (Bloco b = cabeca; b != null; b = b.proximo) lista.add(b);
        return lista;
    }

    /** Representação textual da lista encadeada, ex.: [P1 0 20] -> [H 20 980] */
    @Override
    public String toString() {
        StringBuilder sb = new StringBuilder();
        for (Bloco b = cabeca; b != null; b = b.proximo) {
            sb.append(b);
            if (b.proximo != null) sb.append(" -> ");
        }
        return sb.toString();
    }

    /** Representação compacta em JSON (usada para gerar animações da execução). */
    public String toJson() {
        StringBuilder sb = new StringBuilder("[");
        for (Bloco b = cabeca; b != null; b = b.proximo) {
            sb.append("[").append(b.inicio).append(",").append(b.tamanho).append(",")
              .append(b.isLivre() ? 0 : b.processo.getId()).append("]");
            if (b.proximo != null) sb.append(",");
        }
        return sb.append("]").toString();
    }
}
