**Português** · [English](README.en.md)

# ERP de Carregadores Elétricos

Sistema em Python (terminal) para gerenciar carregadores elétricos e suas ordens de serviço: cadastro, consulta, alteração e remoção de registros, fila de atendimento por prioridade, histórico com desfazer e relatórios.

O projeto tem duas versões, mantidas lado a lado para comparar o desempenho:

| Versão | Arquivo | Estruturas principais |
|---|---|---|
| Parte 1 | [`parte1/TDE_parte1.py`](parte1/TDE_parte1.py) | Listas, busca linear, Insertion Sort |
| Parte 2 (otimizada) | [`parte2/TDE_parte2.py`](parte2/TDE_parte2.py) | Árvore AVL, percursos, busca na árvore, Merge Sort |

Os testes de corretude e o benchmark ficam em [`testes/`](testes).

Só a biblioteca padrão do Python 3 é usada, e todas as estruturas e algoritmos são implementados manualmente.

## Como executar

```bash
python parte2/TDE_parte2.py   # versão otimizada
python parte1/TDE_parte1.py   # versão original
```

Cadastre um carregador (opção **2**), crie uma ordem (opção **6**), atenda a próxima (opção **10**) e veja os relatórios (opção **12**).

## Funcionalidades

- Cadastro, consulta, alteração e remoção de carregadores (nome, local, potência em kW);
- Cadastro, consulta, alteração e remoção de ordens de serviço pendentes;
- Prioridades: 1 (crítica), 2 (alta) e 3 (normal), com ordem de chegada no empate;
- Atendimento da próxima ordem e histórico em pilha, com desfazer do último atendimento;
- Relatórios: listagens, filtro por status, fila de prioridade, histórico e carregadores por potência;
- Validação das entradas. Um carregador com ordens associadas não pode ser removido.

## Parte 2: o que foi otimizado

- **Árvore AVL** (balanceada, manual) como armazenamento principal de carregadores, ordens e da fila de prioridade. Inserir, remover e buscar custam O(log n) no pior caso.
- **Travessias** em ordem (listagens ordenadas e fila), pré-ordem e pós-ordem (relatórios 7 e 8 mostram os carregadores e a altura da árvore).
- **Busca** binária manual sobre a árvore, por código.
- **Merge Sort** (divisão e conquista, estável) no relatório por potência: O(n log n), contra O(n²) do Insertion Sort.
- **Otimização extra:** cada carregador guarda a quantidade de ordens associadas (a checagem de remoção passa de O(m) para O(1)), e o relatório por potência fica em cache até que um carregador seja cadastrado, alterado ou removido.

### Complexidade

| Operação | Parte 1 | Parte 2 |
|---|---|---|
| Buscar por código | O(n) | O(log n) |
| Atender próxima ordem | O(n) | O(log n) |
| Mostrar a fila na ordem de atendimento | O(n²) | O(n) |
| Relatório por potência | O(n²) | O(n log n) (O(1) com cache) |
| Carregador tem ordens? | O(m) | O(1) |
| Cadastrar ordem | O(1) | O(log n) |

## Testes e desempenho

A pasta [`testes/`](testes) reúne:

- [`testes_corretude.py`](testes/testes_corretude.py): invariantes da AVL, percursos, Merge Sort comparado com `sorted`, equivalência da fila com a Parte 1, CRUD, contador `qtd_ordens`, alteração de prioridade e invalidação do cache. Também traz um **teste diferencial**: 3.000 operações aleatórias do menu (entradas válidas e inválidas) rodam nas duas versões, e a saída do terminal precisa ser idêntica;
- [`benchmark.py`](testes/benchmark.py): roda os testes e mede as duas versões com 100, 1.000 e 10.000 registros (5 execuções por cenário, semente fixa 2026);
- [`contagem_operacoes.py`](testes/contagem_operacoes.py): conta os elementos examinados nas buscas e as comparações nas ordenações e confronta com a complexidade teórica;
- [`graficos.py`](testes/graficos.py): gera os gráficos de crescimento do tempo em [`testes/graficos/`](testes/graficos).

Arquivos de resultados:

| Arquivo | Conteúdo |
|---|---|
| [`resultados.csv`](testes/resultados.csv) | Mediana, desvio padrão, ganho e variação por operação e volume |
| [`resultados_repeticoes.csv`](testes/resultados_repeticoes.csv) | Tempo de cada uma das 5 repetições |
| [`contagens.csv`](testes/contagens.csv) | Contagem de operações x teoria |
| [`saida_benchmark.txt`](testes/saida_benchmark.txt) | Saída real do terminal da execução usada no relatório |
| [`saida_testes.txt`](testes/saida_testes.txt) | Saída real dos testes de corretude |

### Como reproduzir os resultados

Requisitos: Python 3.10 ou mais recente. O `matplotlib` só é necessário para os gráficos.

```bash
python testes/testes_corretude.py   # 1. testes de corretude (~5 s)
python testes/benchmark.py          # 2. testes + medições (alguns minutos)
python testes/contagem_operacoes.py # 3. contagem de operações
pip install matplotlib              # 4. (uma vez) biblioteca de gráficos
python testes/graficos.py           # 5. gráficos a partir de resultados.csv
```

Convenções: ganho (x) = tempo base ÷ tempo otimizado; variação (%) = (base − otimizado) ÷ base × 100. A preparação dos dados não é cronometrada e o coletor de lixo fica desligado durante cada medição.

Com 10.000 registros:

| Operação | Parte 1 | Parte 2 |
|---|---:|---:|
| 1.000 buscas por código inexistente | 442 ms | 0,62 ms |
| Listagem por potência (entrada aleatória) | 3.740 ms | 22 ms |
| Atender todas as ordens | 4.584 ms | 33 ms |
| Remover todos os 10.000 carregadores | 1.770 ms | 69 ms |
| 1.000 verificações "carregador tem ordens?" | 280 ms | 0,12 ms |
| Cadastrar 10.000 ordens | 3,1 ms | 96 ms |

A Parte 2 perde no cadastro, porque a AVL paga o balanceamento a cada inserção, na ordenação de uma entrada já decrescente, em que o Insertion Sort faz uma única passada, e na remoção com só 100 registros, em que o `pop` da lista (feito em C) ainda é mais barato que a remoção recursiva na árvore.

![Crescimento do tempo por volume](testes/graficos/crescimento_tempo.png)

## Contexto acadêmico

Trabalho Discente Efetivo (TDE) da disciplina **Algoritmos e Estruturas de Dados** (2026.2), no **UNIFAN — Centro Universitário Nobre**. A Parte 1 reúne listas, pilha, fila de prioridade e busca e ordenação manuais. A Parte 2 otimiza o sistema com árvore balanceada, travessias, busca, divisão e conquista e medição de desempenho.
