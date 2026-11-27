"""Testes de corretude da Parte 2 (AVL, percursos, Merge Sort, fila,
CRUD, contador de ordens, cache) e equivalência com a Parte 1.

Uso (a partir da raiz do projeto):  python testes/testes_corretude.py
"""
import builtins
import contextlib
import io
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

    testar_crud_contador_cache()
    testar_equivalencia_menu()
    print("Testes de corretude: OK")


def testar_crud_contador_cache():
    d = p2.Dados()
    c1 = p2.criar_carregador(d, "A", "x", 50.0)
    c2 = p2.criar_carregador(d, "B", "y", 22.0)
    c3 = p2.criar_carregador(d, "C", "z", 7.0)
    assert [c["codigo"] for c in p2.carregadores_por_potencia(d)] == [1, 2, 3]

    # Contador: criar, transferir e remover ordens.
    o1 = p2.criar_ordem(d, 1, "troca de cabo", 3)
    o2 = p2.criar_ordem(d, 1, "revisão", 2)
    o3 = p2.criar_ordem(d, 2, "limpeza", 3)
    assert (c1["qtd_ordens"], c2["qtd_ordens"], c3["qtd_ordens"]) == (2, 1, 0)
    p2.alterar_ordem_dados(d, o1, "", 3, 3)
    assert (c1["qtd_ordens"], c3["qtd_ordens"]) == (1, 1)
    assert o1["descricao"] == "troca de cabo"      # vazio mantém o valor
    p2.remover_ordem_dados(d, o3)
    assert c2["qtd_ordens"] == 0
    assert p2.buscar_ordem(d, o3["codigo"]) is None
    assert d.fila_prioridade.tamanho == 2

    # Remoção bloqueada com ordens; liberada sem ordens.
    assert p2.remover_carregador_dados(d, c1) is False
    assert p2.buscar_carregador(d, 1) is c1
    assert p2.remover_carregador_dados(d, c2) is True
    assert p2.buscar_carregador(d, 2) is None
    print("[OK] CRUD e contador qtd_ordens: criar, transferir e remover "
          "ordens; remoção bloqueada com ordens e liberada sem ordens")

    # Alteração de prioridade reposiciona a ordem e preserva a chegada.
    o4 = p2.criar_ordem(d, 3, "inspeção", 3)
    assert [o["codigo"] for o in d.fila_prioridade.em_ordem()] == [2, 1, 4]
    p2.alterar_ordem_dados(d, o4, "", 3, 1)
    assert [o["codigo"] for o in d.fila_prioridade.em_ordem()] == [4, 2, 1]
    p2.alterar_ordem_dados(d, o4, "", 3, 3)        # volta: segue a chegada
    assert [o["codigo"] for o in d.fila_prioridade.em_ordem()] == [2, 1, 4]
    d.fila_prioridade.validar()
    print("[OK] Alteração de prioridade: a ordem muda de posição na fila e "
          "o desempate pela chegada é mantido")

    # Cache: reaproveitado sem mudanças; descartado em cada alteração.
    primeiro = p2.carregadores_por_potencia(d)
    assert p2.carregadores_por_potencia(d) is primeiro
    p2.alterar_carregador_dados(d, c3, "", "", 99.0)
    assert d.cache_potencia is None
    assert [c["codigo"] for c in p2.carregadores_por_potencia(d)] == [3, 1]
    p2.criar_carregador(d, "D", "w", 150.0)
    assert d.cache_potencia is None
    assert [c["codigo"] for c in p2.carregadores_por_potencia(d)] == [4, 3, 1]
    p2.remover_carregador_dados(d, p2.buscar_carregador(d, 4))
    assert d.cache_potencia is None
    assert [c["codigo"] for c in p2.carregadores_por_potencia(d)] == [3, 1]
    print("[OK] Cache do relatório: reaproveitado sem mudanças e descartado "
          "ao cadastrar, alterar e remover carregadores")


def _executar(funcao, args, respostas):
    """Executa uma função do menu com as respostas dadas ao input().
    Devolve a saída do terminal (com os prompts) e o retorno."""
    entradas = iter(respostas)

    def falso_input(prompt=""):
        print(prompt, end="")
        return next(entradas)

    original = builtins.input
    builtins.input = falso_input
    saida = io.StringIO()
    try:
        with contextlib.redirect_stdout(saida):
            retorno = funcao(*args)
    finally:
        builtins.input = original
    return saida.getvalue(), retorno


def testar_equivalencia_menu(operacoes=3000):
    """Teste diferencial: a mesma sequência aleatória de operações do menu
    (entradas válidas e inválidas) é executada nas duas versões, e a saída
    do terminal precisa ser idêntica."""
    rnd = random.Random(SEMENTE_TESTES)
    car, ordens, fila, hist = [], [], [], []
    prox = {"car": 1, "ord": 1}
    d = p2.Dados()
    contagem = {}

    def codigo(chave):
        if rnd.random() < 0.05:
            return "abc"
        return str(rnd.randint(0, prox[chave] + 1))

    def potencia():
        return rnd.choice(["7,4", "11", "22", "50", "150", "350", "22",
                           "", "abc", "-5", "0", "inf"])

    def comparar(nome, f1, a1, f2, a2, respostas):
        s1, r1 = _executar(f1, a1, respostas)
        s2, _ = _executar(f2, a2, respostas)
        assert s1 == s2, f"saídas diferentes em {nome}:\n{s1}\n---\n{s2}"
        contagem[nome] = contagem.get(nome, 0) + 1
        return r1

    for _ in range(operacoes):
        op = rnd.choices(
            ["cad_car", "cons_car", "alt_car", "rem_car", "cad_ord",
             "cons_ord", "alt_ord", "rem_ord", "atender", "desfazer",
             "relatorio"],
            weights=[12, 4, 6, 6, 18, 4, 8, 6, 14, 6, 6])[0]
        sn = rnd.choice(["s", "s", "n"])
        if op == "cad_car":
            nome = rnd.choice(["Rápido", "Lento", "Posto", ""])
            resp = [nome, rnd.choice(["Centro", "Shopping", ""]), potencia()]
            if comparar(op, p1.cadastrar_carregador, (car, prox["car"]),
                        p2.cadastrar_carregador, (d,), resp):
                prox["car"] += 1
        elif op == "cons_car":
            comparar(op, p1.consultar_carregador, (car,),
                     p2.consultar_carregador, (d,), [codigo("car")])
        elif op == "alt_car":
            resp = [codigo("car"), rnd.choice(["", "Novo"]),
                    rnd.choice(["", "Rua"]), potencia()]
            comparar(op, p1.alterar_carregador, (car,),
                     p2.alterar_carregador, (d,), resp)
        elif op == "rem_car":
            comparar(op, p1.remover_carregador, (car, ordens),
                     p2.remover_carregador, (d,), [codigo("car"), sn])
        elif op == "cad_ord":
            resp = [codigo("car"), rnd.choice(["Troca", "Revisão", ""]),
                    rnd.choice(["1", "2", "3", "3", "0", "x"])]
            if comparar(op, p1.cadastrar_ordem,
                        (ordens, car, fila, prox["ord"]),
                        p2.cadastrar_ordem, (d,), resp):
                prox["ord"] += 1
        elif op == "cons_ord":
            comparar(op, p1.consultar_ordem, (ordens, car),
                     p2.consultar_ordem, (d,), [codigo("ord")])
        elif op == "alt_ord":
            resp = [codigo("ord"), rnd.choice(["", "Nova"]),
                    rnd.choice(["", "", codigo("car")]),
                    rnd.choice(["", "1", "2", "3", "7"])]
            comparar(op, p1.alterar_ordem, (ordens, car),
                     p2.alterar_ordem, (d,), resp)
        elif op == "rem_ord":
            comparar(op, p1.remover_ordem, (ordens, fila, car),
                     p2.remover_ordem, (d,), [codigo("ord"), sn])
        elif op == "atender":
            comparar(op, p1.atender_proxima_ordem, (fila, hist, car),
                     p2.atender_proxima_ordem, (d,), [])
        elif op == "desfazer":
            comparar(op, p1.desfazer_atendimento, (fila, hist, car),
                     p2.desfazer_atendimento, (d,), [])
        else:
            rel = rnd.randint(1, 6)
            if rel == 1:
                comparar("relatorio", p1.listar_carregadores, (car,),
                         p2.listar_carregadores, (d,), [])
            elif rel == 2:
                comparar("relatorio", p1.listar_ordens, (ordens, car),
                         p2.listar_ordens, (d,), [])
            elif rel == 3:
                status = rnd.choice(["pendente", "concluida", "outro"])
                comparar("relatorio", p1.filtrar_ordens_status,
                         (ordens, car), p2.filtrar_ordens_status, (d,),
                         [status])
            elif rel == 4:
                comparar("relatorio", p1.mostrar_fila_prioridade,
                         (fila, car), p2.mostrar_fila_prioridade, (d,), [])
            elif rel == 5:
                comparar("relatorio", p1.mostrar_historico, (hist, car),
                         p2.mostrar_historico, (d,), [])
            else:
                comparar("relatorio", p1.listar_carregadores_por_potencia,
                         (car,), p2.listar_carregadores_por_potencia, (d,),
                         [])

    # Estado final igual e contadores coerentes com as ordens.
    assert [c["codigo"] for c in car] == \
        [c["codigo"] for c in d.carregadores.em_ordem()]
    assert [o["codigo"] for o in ordens] == \
        [o["codigo"] for o in d.ordens_servico.em_ordem()]
    for c in d.carregadores.em_ordem():
        esperado = sum(1 for o in ordens if o["carregador_id"] == c["codigo"])
        assert c["qtd_ordens"] == esperado
    d.carregadores.validar()
    d.ordens_servico.validar()
    d.fila_prioridade.validar()
    print(f"[OK] Equivalência com a Parte 1: {operacoes} operações do menu "
          f"(válidas e inválidas) com saída idêntica no terminal; "
          f"{len(car)} carregadores e {len(ordens)} ordens no fim")


if __name__ == "__main__":
    testar()
