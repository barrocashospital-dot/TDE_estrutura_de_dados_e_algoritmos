[Português](README.md) · **English**

# Electric Vehicle Charger ERP

A Python (terminal) system to manage electric vehicle chargers and their service orders: create, read, update and delete records, a priority-based service queue, a reversible history (undo) and reports.

The project has two versions, kept side by side to compare performance:

| Version | File | Main data structures |
|---|---|---|
| Part 1 | [`parte1/TDE_parte1.py`](parte1/TDE_parte1.py) | Lists, linear search, Insertion Sort |
| Part 2 (optimized) | [`parte2/TDE_parte2.py`](parte2/TDE_parte2.py) | AVL tree, tree traversals, tree search, Merge Sort |

The correctness tests and the benchmark are in [`testes/`](testes).

Only the Python 3 standard library is used, and every data structure and algorithm is implemented by hand. The program menus and messages are in Portuguese.

## How to run

```bash
python parte2/TDE_parte2.py   # optimized version
python parte1/TDE_parte1.py   # original version
```

Register a charger (option **2**), create a service order (option **6**), serve the next one (option **10**) and look at the reports (option **12**).

## Features

- Create, read, update and delete chargers (name, location, power in kW);
- Create, read, update and delete pending service orders;
- Priorities: 1 (critical), 2 (high) and 3 (normal), with arrival order breaking ties;
- Serving the next order and a stack-based history, with undo of the last service;
- Reports: listings, filter by status, priority queue, history and chargers by power;
- Input validation. A charger that still has orders cannot be removed.

## Part 2: what was optimized

- **AVL tree** (self-balancing, hand-written) as the main storage for chargers, orders and the priority queue. Insert, remove and search cost O(log n) in the worst case.
- **Traversals**: in-order (sorted listings and the queue), pre-order and post-order (reports 7 and 8 show the chargers and the tree height).
- **Binary search** by code, written by hand over the tree.
- **Merge Sort** (divide and conquer, stable) in the power report: O(n log n), against O(n²) for Insertion Sort.
- **Extra optimization:** each charger keeps the number of orders linked to it (the removal check goes from O(m) to O(1)), and the power report stays cached until a charger is created, changed or removed.

### Complexity

| Operation | Part 1 | Part 2 |
|---|---|---|
| Search by code | O(n) | O(log n) |
| Serve the next order | O(n) | O(log n) |
| Show the queue in service order | O(n²) | O(n) |
| Power report | O(n²) | O(n log n) (O(1) with cache) |
| Does the charger have orders? | O(m) | O(1) |
| Create an order | O(1) | O(log n) |

## Tests and performance

The [`testes/`](testes) folder contains:

- [`testes_corretude.py`](testes/testes_corretude.py): AVL invariants, traversals, Merge Sort compared with `sorted`, queue equivalence with Part 1, CRUD, the `qtd_ordens` counter, priority changes and cache invalidation. It also includes a **differential test**: 3,000 random menu operations (valid and invalid inputs) run on both versions, and the terminal output must be identical;
- [`benchmark.py`](testes/benchmark.py): runs the tests and measures both versions with 100, 1,000 and 10,000 records (5 runs per scenario, fixed seed 2026);
- [`contagem_operacoes.py`](testes/contagem_operacoes.py): counts the elements examined in searches and the comparisons in sorting, and compares them with the theoretical complexity;
- [`graficos.py`](testes/graficos.py): draws the time-growth charts in [`testes/graficos/`](testes/graficos).

Result files:

| File | Content |
|---|---|
| [`resultados.csv`](testes/resultados.csv) | Median, standard deviation, speedup and variation per operation and size |
| [`resultados_repeticoes.csv`](testes/resultados_repeticoes.csv) | Time of each of the 5 runs |
| [`contagens.csv`](testes/contagens.csv) | Operation counts vs. theory |
| [`saida_benchmark.txt`](testes/saida_benchmark.txt) | Real terminal output of the run used in the report |
| [`saida_testes.txt`](testes/saida_testes.txt) | Real output of the correctness tests |

### How to reproduce the results

Requirements: Python 3.10 or newer. `matplotlib` is only needed for the charts.

```bash
python testes/testes_corretude.py   # 1. correctness tests (~5 s)
python testes/benchmark.py          # 2. tests + measurements (a few minutes)
python testes/contagem_operacoes.py # 3. operation counts
pip install matplotlib              # 4. (once) charting library
python testes/graficos.py           # 5. charts from resultados.csv
```

Conventions: speedup (x) = base time ÷ optimized time; variation (%) = (base − optimized) ÷ base × 100. Data preparation is not timed, and the garbage collector is disabled during each measurement.

With 10,000 records:

| Operation | Part 1 | Part 2 |
|---|---:|---:|
| 1,000 searches for a missing code | 442 ms | 0.62 ms |
| Power listing (random input) | 3,740 ms | 22 ms |
| Serve all orders | 4,584 ms | 33 ms |
| Remove all 10,000 chargers | 1,770 ms | 69 ms |
| 1,000 "does the charger have orders?" checks | 280 ms | 0.12 ms |
| Create 10,000 orders | 3.1 ms | 96 ms |

Part 2 loses on order creation, because the AVL pays for rebalancing on every insertion; on sorting an input that is already in descending order, where Insertion Sort makes a single pass; and on removal with only 100 records, where the list `pop` (done in C) is still cheaper than the recursive removal in the tree.

![Time growth by size](testes/graficos/crescimento_tempo.png)

## Academic context

Coursework (TDE) for the **Algorithms and Data Structures** course (2026.2) at **UNIFAN — Centro Universitário Nobre**. Part 1 brings together lists, stack, priority queue and hand-written search and sorting. Part 2 optimizes the system with a balanced tree, traversals, search, divide and conquer, and performance measurement.
