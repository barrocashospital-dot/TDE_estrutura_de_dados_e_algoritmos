"""Testes de corretude da Parte 2 (AVL, percursos, Merge Sort e fila).

Uso (a partir da raiz do projeto):  python testes/testes_corretude.py
"""
import os
import random
import sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(RAIZ, "..", "parte1"))
sys.path.insert(0, os.path.join(RAIZ, "..", "parte2"))

import TDE_parte1 as p1  # noqa: E402
import TDE_parte2 as p2  # noqa: E402

SEMENTE_TESTES = 42


def testar():
    rnd = random.Random(SEMENTE_TESTES)

    # AVL: invariantes após inserções/remoções aleatórias + percursos.
    arv = p2.ArvoreAVL()
    ref = {}
    for _ in range(5000):
        k = rnd.randint(0, 800)
        if rnd.random() < 0.6:
            arv.inserir(k, k * 2)
            ref[k] = k * 2
        else:
            assert arv.remover(k) == (k in ref)
            ref.pop(k, None)
        assert arv.tamanho == len(ref)
    arv.validar()
    assert arv.em_ordem() == [ref[k] for k in sorted(ref)]
    assert sorted(arv.pre_ordem()) == sorted(arv.pos_ordem()) == arv.em_ordem()
    for k in range(-5, 810):
        assert arv.buscar(k) == ref.get(k)
    print(f"[OK] AVL após 5.000 inserções/remoções aleatórias: {len(ref)} "
          f"chaves, altura {arv.altura()}, invariantes válidas, "
          f"815 buscas conferidas")

    # Inserção sequencial (pior caso da BST) mantém altura logarítmica.
    seq = p2.ArvoreAVL()
    for k in range(1, 4096):
        seq.inserir(k, k)
    seq.validar()
    assert seq.altura() <= 13, seq.altura()
    print(f"[OK] Inserção sequencial de 4.095 chaves: altura {seq.altura()} "
          f"(máximo aceito: 13)")

    # Pré-ordem / pós-ordem em árvore conhecida.
    pequena = p2.ArvoreAVL()
    for k in [2, 1, 3]:
        pequena.inserir(k, k)
    assert pequena.pre_ordem() == [2, 1, 3]
    assert pequena.pos_ordem() == [1, 3, 2]
    assert pequena.em_ordem() == [1, 2, 3]
    print("[OK] Percursos: em ordem [1, 2, 3], pré-ordem [2, 1, 3], "
          "pós-ordem [1, 3, 2]")

    # Merge sort: igual ao sorted estável por potência decrescente.
    lista = [{"codigo": i, "potencia_kw": rnd.choice([7, 11, 22, 50, 150])}
             for i in range(3000)]
    esperado = sorted(lista, key=lambda c: -c["potencia_kw"])
    assert p2.merge_sort_carregadores(lista) == esperado
    assert p2.merge_sort_carregadores([]) == []
    print("[OK] Merge Sort igual a sorted() em 3.000 carregadores "
          "(ordenação estável)")

    # Fila: a Parte 2 atende na mesma ordem que a Parte 1 (simulação).
    d2 = p2.Dados()
    for i in range(20):
        p2.criar_carregador(d2, f"c{i}", "x", 10.0 + i)
    fila1, hist1 = [], []
    atendidas = desfeitas = 0
    for _ in range(4000):
        r = rnd.random()
        if r < 0.5:
            prio = rnd.randint(1, 3)
            o2 = p2.criar_ordem(d2, rnd.randint(1, 20), "d", prio)
            fila1.append({"codigo": o2["codigo"], "prioridade": prio,
                          "status": "pendente"})
        elif r < 0.85:
            o2 = p2.atender_proxima(d2)
            i1 = p1.indice_maior_prioridade(fila1)
            if i1 == -1:
                assert o2 is None
            else:
                o1 = fila1.pop(i1)
                hist1.append(o1)
                assert o1["codigo"] == o2["codigo"]
                atendidas += 1
        else:
            o2 = p2.desfazer_ultimo(d2)
            if not hist1:
                assert o2 is None
            else:
                o1 = hist1.pop()
                fila1.append(o1)
                assert o1["codigo"] == o2["codigo"]
                desfeitas += 1
    d2.fila_prioridade.validar()
    print(f"[OK] Fila igual à da Parte 1 em 4.000 operações: {atendidas} "
          f"atendimentos e {desfeitas} desfazer com a mesma ordem")
    print("Testes de corretude: OK")


if __name__ == "__main__":
    testar()
