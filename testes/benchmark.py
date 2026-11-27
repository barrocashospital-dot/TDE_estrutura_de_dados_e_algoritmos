"""Benchmark: Parte 1 (listas) x Parte 2 (AVL).

Uso (a partir da raiz do projeto):
    python testes/benchmark.py            # testes + medições
    python testes/testes_corretude.py     # apenas os testes de corretude

Antes de medir, executa os testes de corretude. As medições usam 100,
1.000 e 10.000 registros e salvam os tempos em testes/resultados.csv.
"""
import csv
import gc
import os
import random
import statistics
import sys
import time

RAIZ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(RAIZ, "..", "parte1"))
sys.path.insert(0, os.path.join(RAIZ, "..", "parte2"))

import TDE_parte1 as p1  # noqa: E402
import TDE_parte2 as p2  # noqa: E402
from testes_corretude import testar  # noqa: E402

SEMENTE = 2026
TAMANHOS = [100, 1000, 10000]
REPETICOES = 5
CONSULTAS = 1000


def medir(preparo, medida):
    """Tempos em ms de REPETICOES execuções; o preparo não é cronometrado."""
    tempos = []
    for _ in range(REPETICOES):
        estado = preparo()
        gc.collect()
        gc.disable()
        t0 = time.perf_counter()
        medida(estado)
        t1 = time.perf_counter()
        gc.enable()
        tempos.append((t1 - t0) * 1000)
    return tempos


def potencias(n, ordem):
    rnd = random.Random(SEMENTE + n)
    valores = [round(rnd.uniform(3.7, 350.0), 1) for _ in range(n)]
    if ordem == "ordenada":        # já em ordem decrescente (a desejada)
        valores.sort(reverse=True)
    elif ordem == "inversa":       # ordem crescente (oposta à desejada)
        valores.sort()
    return valores


def base_v1(n, ordem="aleatoria"):
    return [{"codigo": i, "nome": "n", "local": "l", "potencia_kw": p}
            for i, p in enumerate(potencias(n, ordem), start=1)]


def base_v2(n, ordem="aleatoria"):
    dados = p2.Dados()
    for p in potencias(n, ordem):
        p2.criar_carregador(dados, "n", "l", p)
    return dados


def busca(n, existente):
    rnd = random.Random(SEMENTE)
    if existente:
        codigos = [rnd.randint(1, n) for _ in range(CONSULTAS)]
    else:
        codigos = [n + rnd.randint(1, n) for _ in range(CONSULTAS)]
    lista, dados = base_v1(n), base_v2(n)

    def v1(_):
        for c in codigos:
            p1.buscar_indice_carregador(lista, c)

    def v2(_):
        for c in codigos:
            p2.buscar_carregador(dados, c)

    return medir(lambda: None, v1), medir(lambda: None, v2)


def listagem(n, ordem):
    lista, dados = base_v1(n, ordem), base_v2(n, ordem)

    def prep_v2():
        dados.cache_potencia = None    # primeira geração: sem cache
        return dados

    return (medir(lambda: None,
                  lambda _: p1.insertion_sort_carregadores(lista)),
            medir(prep_v2, p2.carregadores_por_potencia))


def listagem_repetida(n):
    """Segunda geração do relatório sem alterações nos carregadores."""
    lista, dados = base_v1(n), base_v2(n)
    p2.carregadores_por_potencia(dados)   # aquece o cache
    return (medir(lambda: None,
                  lambda _: p1.insertion_sort_carregadores(lista)),
            medir(lambda: None,
                  lambda _: p2.carregadores_por_potencia(dados)))


def atendimento(n):
    rnd = random.Random(SEMENTE)
    prioridades = [rnd.randint(1, 3) for _ in range(n)]

    def prep_v1():
        return [{"codigo": i, "prioridade": p, "status": "pendente"}
                for i, p in enumerate(prioridades, start=1)]

    # Mesmo trabalho de atender_proxima_ordem (Parte 1), sem o print:
    # retira da fila, marca como concluída e empilha no histórico.
    def med_v1(fila):
        historico = []
        while fila:
            ordem = fila.pop(p1.indice_maior_prioridade(fila))
            ordem["status"] = "concluida"
            historico.append(ordem)

    def prep_v2():
        dados = p2.Dados()
        p2.criar_carregador(dados, "n", "l", 11.0)
        for p in prioridades:
            p2.criar_ordem(dados, 1, "d", p)
        return dados

    def med_v2(dados):
        while p2.atender_proxima(dados) is not None:
            pass

    return medir(prep_v1, med_v1), medir(prep_v2, med_v2)


def checagem_remocao(n):
    """CONSULTAS verificações de 'carregador tem ordens?' (pior caso:
    o carregador consultado não tem ordens; há n ordens de outro)."""
    ordens = [{"codigo": i, "carregador_id": 2} for i in range(1, n + 1)]
    dados = p2.Dados()
    p2.criar_carregador(dados, "a", "l", 1.0)
    p2.criar_carregador(dados, "b", "l", 2.0)
    for _ in range(n):
        p2.criar_ordem(dados, 2, "d", 3)

    def v1(_):
        for _ in range(CONSULTAS):
            for o in ordens:
                if o["carregador_id"] == 1:
                    break

    def v2(_):
        for _ in range(CONSULTAS):
            p2.buscar_carregador(dados, 1)["qtd_ordens"] > 0

    return medir(lambda: None, v1), medir(lambda: None, v2)


def cadastro(n):
    rnd = random.Random(SEMENTE)
    prioridades = [rnd.randint(1, 3) for _ in range(n)]
    carregadores = base_v1(1)

    # Mesmo trabalho de cadastrar_ordem (Parte 1), sem input/print:
    # valida o carregador pela busca e insere na lista e na fila.
    def v1(_):
        ordens, fila = [], []
        for i, p in enumerate(prioridades, start=1):
            p1.buscar_indice_carregador(carregadores, 1)
            o = {"codigo": i, "carregador_id": 1, "descricao": "d",
                 "prioridade": p, "status": "pendente"}
            ordens.append(o)
            fila.append(o)

    def prep_v2():
        dados = p2.Dados()
        p2.criar_carregador(dados, "n", "l", 11.0)
        return dados

    def v2(dados):
        for p in prioridades:
            p2.criar_ordem(dados, 1, "d", p)

    return medir(lambda: None, v1), medir(prep_v2, v2)


def remocao(n):
    """Remove todos os n carregadores, em ordem aleatória (nenhum tem
    ordens). Parte 1: busca linear + pop da lista, como em
    remover_carregador; Parte 2: busca + remoção na AVL."""
    codigos = list(range(1, n + 1))
    random.Random(SEMENTE).shuffle(codigos)

    def med_v1(lista):
        for c in codigos:
            indice = p1.buscar_indice_carregador(lista, c)
            lista.pop(indice)

    def med_v2(dados):
        for c in codigos:
            p2.remover_carregador_dados(dados, p2.buscar_carregador(dados, c))

    return (medir(lambda: base_v1(n), med_v1),
            medir(lambda: base_v2(n), med_v2))


CENARIOS = [
    ("Busca existente (1.000 consultas)", lambda n: busca(n, True)),
    ("Busca inexistente (1.000 consultas)", lambda n: busca(n, False)),
    ("Listagem por potência - aleatória", lambda n: listagem(n, "aleatoria")),
    ("Listagem por potência - já ordenada",
     lambda n: listagem(n, "ordenada")),
    ("Listagem por potência - inversa", lambda n: listagem(n, "inversa")),
    ("Listagem por potência - repetida (cache)", listagem_repetida),
    ("Atender todas as ordens", atendimento),
    ("Verificar ordens do carregador (1.000x)", checagem_remocao),
    ("Cadastro de ordens", cadastro),
    ("Remoção de todos os carregadores", remocao),
]


def main():
    testar()
    print(f"Python {sys.version.split()[0]} | semente {SEMENTE} | "
          f"mediana de {REPETICOES} execuções")
    linhas = []
    repeticoes = []
    print("| Operação | Registros | Base (ms) | Otimizada (ms) | Ganho (x) "
          "| Variação (%) |")
    print("|---|---:|---:|---:|---:|---:|")
    for nome, funcao in CENARIOS:
        for n in TAMANHOS:
            tempos_base, tempos_otim = funcao(n)
            base = statistics.median(tempos_base)
            otim = statistics.median(tempos_otim)
            ganho = base / otim
            variacao = (base - otim) / base * 100
            linhas.append([nome, n, f"{base:.4f}", f"{otim:.4f}",
                           f"{ganho:.2f}", f"{variacao:.1f}",
                           f"{statistics.stdev(tempos_base):.4f}",
                           f"{statistics.stdev(tempos_otim):.4f}"])
            for versao, tempos in (("base", tempos_base),
                                   ("otimizada", tempos_otim)):
                for i, t in enumerate(tempos, start=1):
                    repeticoes.append([nome, n, versao, i, f"{t:.4f}"])
            print(f"| {nome} | {n} | {base:.3f} | {otim:.3f} | "
                  f"{ganho:.2f} | {variacao:.1f} |", flush=True)

    with open(os.path.join(RAIZ, "resultados.csv"), "w",
              newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["operacao", "registros", "base_ms", "otimizada_ms",
                    "ganho_x", "variacao_pct", "desvio_base_ms",
                    "desvio_otimizada_ms"])
        w.writerows(linhas)
    with open(os.path.join(RAIZ, "resultados_repeticoes.csv"), "w",
              newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["operacao", "registros", "versao", "repeticao",
                    "tempo_ms"])
        w.writerows(repeticoes)


if __name__ == "__main__":
    main()
