package simulador;

import java.util.Random;

/**
 * Gera processos com ID incremental e tamanho aleatório no intervalo [10, 50].
 * Recebe uma semente para que os quatro algoritmos recebam exatamente a mesma
 * sequência de processos em cada execução (comparação justa).
 */
public class GeradorDeProcessos {
    public static final int TAMANHO_MIN = 10;
    public static final int TAMANHO_MAX = 50;

    private final Random random;
    private int proximoId = 1;

    public GeradorDeProcessos(long semente) {
        this.random = new Random(semente);
    }

    public Processo gerar() {
        int tamanho = TAMANHO_MIN + random.nextInt(TAMANHO_MAX - TAMANHO_MIN + 1);
        return new Processo(proximoId++, tamanho);
    }
}
