# Necessidades do Mametchi

As três barras começam a **100%** sempre que a aplicação inicia. Diminuem enquanto a aplicação está aberta e param em 0%. Os tempos abaixo partem de 100%, sem intervenções do utilizador.

| Necessidade | Barra | Taxa relativa | Até 0% em modo normal | Até 0% em demonstração | Como recuperar |
|---|---|---:|---:|---:|---|
| Saciedade | `FOOD` | 1,0 | 14 h | 60 s | FEED dá até 25 pontos por alimento |
| Higiene | `CLEAN` | 0,7 | 20 h | 85,7 s | A onda repõe a higiene a 100% |
| Felicidade | `FUN` | 0,5 | 28 h | 120 s | PLAY concede 0, 5, 10 ou 25 pontos por 0, 1, 2 ou 3 acertos no fim da partida (máximo de 100%) |

## 🍙 Saciedade · FEED

O morango, o onigiri e a bolacha têm o mesmo valor nutricional. Agarra o alimento com a pinça e leva-o à boca do Mametchi.

| Saciedade antes de comer | Ganho | Saciedade logo após comer |
|---|---:|---:|
| 0% | 25 pontos | 25% |
| 50% | 25 pontos | 75% |
| 75% | 25 pontos | 100% |
| 90% | 10 pontos | 100% |
| 100% | 0 pontos | 100% |

O ganho acontece uma vez, no contacto com a boca. O Mametchi mastiga durante **1,5 s** e agradece durante **2 s**. A saciedade continua a diminuir durante a animação.

A proximidade da comida agarrada ativa a expressão `HUNGRY`. A barra chegar a 0% ainda não provoca uma expressão própria.

## 🧼 Higiene · CLEAN

Os cocós aparecem automaticamente, mesmo com o menu fechado. Cada um tem duas linhas onduladas de mau cheiro.

| Higiene real | Cocós no chão | Posição inicial do novo cocó | Modo normal | Demonstração |
|---|---|---|---:|---:|
| Acima de 70% até 100% | Nenhum | — | Início | Início |
| Acima de 40% até 70% | 💩 | Esquerda (15% da largura) | 6 h | 25,7 s |
| Acima de 20% até 40% | 💩 💩 | Direita (85%) | 12 h | 51,4 s |
| De 0% a 20% | 💩 💩 💩 | Centro (50%) | 16 h | 68,6 s |

Com **40% de higiene ou menos** (`HIGIENE_TRISTE`), o Mametchi fica com os olhos em U enquanto caminha, segue o utilizador ou descansa. A expressão substitui o sorriso de chegada. As viragens e as animações de alimentação mantêm os sprites habituais.

O jogo compara o valor exato da higiene com cada limite. O visor arredonda a percentagem. Por exemplo, com 70,4% o visor já mostra 70%, mas o primeiro cocó só aparece quando a higiene chega a 70% ou menos.

**Limpar** — Seleciona CLEAN e desliza a mão lateralmente, sem fazer pinça. A onda segue o gesto durante 1,4 s e remove os cocós por onde passa. Ao sair do ecrã, repõe a higiene a 100% e encerra o modo. O Mametchi agradece durante 2 s.

**Brincar com a pinça (opcional)** — Em CLEAN, aproxima a pinça de um cocó para o transportar. Se o aproximares a 180 px do centro do Mametchi, ele foge para o lado oposto ao dobro da velocidade normal. Enquanto seguras o cocó, ele espera quando está fora de alcance ou encostado à margem. Ao soltar a pinça por mais de 0,35 s ou abrir o menu, o cocó cai na vertical e fica no chão onde o largaste. Podes voltar a agarrá-lo mesmo durante a queda.

## 🧸 Felicidade · FUN

| Felicidade | Modo normal | Demonstração |
|---|---:|---:|
| 100% | Início | Início |
| 75% | 7 h | 30 s |
| 50% | 14 h | 60 s |
| 25% | 21 h | 90 s |
| 0% | 28 h | 120 s |

Estes valores servem para acompanhar a barra durante os testes. Ainda não desencadeiam reações. A expressão `HAPPY` aparece quando o Mametchi chega ao alvo que segue e não aumenta a barra `FUN`.

## ⏱️ Modo de demonstração

Em [config.py](src/config.py), `MODO_DEMONSTRACAO = True` acelera as três necessidades **840 vezes**. A referência passa de 14 horas (50 400 segundos) para 60 segundos. Os gestos e as animações mantêm a duração habitual.

**Teste rápido** — Inicia a aplicação e espera 60 segundos sem alimentar o Mametchi. Deverás ver aproximadamente **FOOD 0% · CLEAN 30% · FUN 50%** e dois cocós.

A cada fotograma, a perda em pontos percentuais é calculada por `100 × taxa × tempo decorrido / duração de referência`, com ambos os tempos em segundos. A aplicação contabiliza no máximo 0,1 s por fotograma. Se a webcam ficar lenta, os tempos reais podem ser maiores.

## Onde ajustar os parâmetros

| Parâmetros | Valor atual | Ficheiro |
|---|---|---|
| `MODO_DEMONSTRACAO` | `True` para demonstração, `False` para modo normal | [config.py](src/config.py) |
| `DURACAO_NECESSIDADES_HORAS` e `DURACAO_DEMONSTRACAO_SEGUNDOS` | 14 h e 60 s | [config.py](src/config.py) |
| `TAXA_SACIEDADE`, `TAXA_HIGIENE` e `TAXA_FELICIDADE` | 1,0 · 0,7 · 0,5 | [config.py](src/config.py) |
| `COCOS` | Pares de limite de higiene e posição horizontal | [config.py](src/config.py) |
| `INTERVALO_LOG_NECESSIDADES` | 5 s entre registos no terminal | [config.py](src/config.py) |
| `valor_nutricional` em `Mametchi.comer()` | 25 pontos | [pet.py](src/pet/pet.py) |

A lógica de atualização está em [needs.py](src/pet/needs.py). O desenho dos cocós e das linhas de cheiro está em [cleaning.py](src/pet/cleaning.py).
