package simulador;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/**
 * Testes de consistência da lista encadeada: após milhares de operações aleatórias,
 * verifica que os segmentos são contíguos, cobrem as 1000 unidades e que nunca
 * existem dois buracos adjacentes (a união sempre ocorre).
 * Uso: java -cp bin simulador.TesteMemoria
 */
public class TesteMemoria {
    public static void main(String[] args) {
        for (AlgoritmoAlocacao alg : AlgoritmoAlocacao.todos()) {
            Random rnd = new Random(1);
            for (int exec = 0; exec < 200; exec++) {
                alg.reiniciar();
                Memoria m = new Memoria();
                GeradorDeProcessos g = new GeradorDeProcessos(exec);
                List<Processo> alocados = new ArrayList<>();
                for (int op = 0; op < 500; op++) {
                    if (rnd.nextInt(3) < 2) {
                        Processo p = g.gerar();
                        if (p.getTamanho() < 10 || p.getTamanho() > 50) throw new AssertionError("tamanho fora do intervalo");
                        Bloco b = alg.buscar(m, p.getTamanho());
                        if (b != null) { m.alocar(b, p); alg.aposAlocacao(m, b); alocados.add(p); }
                        else if (m.getMaiorBlocoLivre() >= p.getTamanho()) throw new AssertionError(alg.getNome() + " descartou havendo espaço");
                    } else if (!alocados.isEmpty()) {
                        m.desalocar(alocados.remove(rnd.nextInt(alocados.size())));
                    }
                    verificar(m);
                }
            }
            System.out.println("OK  " + alg.getNome());
        }
        System.out.println("Todos os testes passaram.");
    }

    private static void verificar(Memoria m) {
        int esperado = 0;
        Bloco ant = null;
        for (Bloco b = m.getCabeca(); b != null; b = b.proximo) {
            if (b.inicio != esperado) throw new AssertionError("segmentos não contíguos: " + m);
            if (b.tamanho <= 0) throw new AssertionError("bloco de tamanho inválido");
            if (b.anterior != ant) throw new AssertionError("ponteiro 'anterior' inconsistente");
            if (ant != null && ant.isLivre() && b.isLivre()) throw new AssertionError("buracos adjacentes não unidos: " + m);
            esperado += b.tamanho;
            ant = b;
        }
        if (esperado != m.getTamanhoTotal()) throw new AssertionError("tamanho total incorreto");
    }
}
