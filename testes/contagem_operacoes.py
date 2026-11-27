"""Contagem de operações: Parte 1 x Parte 2, confrontada com a teoria.

Uso (a partir da raiz do projeto):  python testes/contagem_operacoes.py

Conta, sem alterar o código das duas versões:
  - elementos examinados por busca (busca linear x busca na AVL);
  - comparações de potência na ordenação (Insertion Sort x Merge Sort).
Os resultados são salvos em testes/contagens.csv.
"""
import csv
import math
import os
import random
import sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(RAIZ, "..", "parte1"))
sys.path.insert(0, os.path.join(RAIZ, "..", "parte2"))

import TDE_parte1 as p1  # noqa: E402
import TDE_parte2 as p2  # noqa: E402
from benchmark import SEMENTE, TAMANHOS, CONSULTAS, base_v1, base_v2, \
    potencias  # noqa: E402


class ChaveContada:
    """Código de busca que conta quantos elementos foram examinados
    (cada teste de igualdade = um elemento visitado)."""
    examinados = 0

    def __init__(self, valor):
        self.valor = valor

    def __eq__(self, outro):
        ChaveContada.examinados += 1
        return self.valor == outro

    def __lt__(self, outro):
        return self.valor < outro


class CarregadorContado(dict):
    """Carregador que conta os acessos a 'potencia_kw'. Cada comparação
    de ordenação lê a potência de dois carregadores."""
    leituras = 0

    def __getitem__(self, campo):
        if campo == "potencia_kw":
            CarregadorContado.leituras += 1
        return dict.__getitem__(self, campo)


def contar_busca(n, existente):
    rnd = random.Random(SEMENTE)
    if existente:
        codigos = [rnd.randint(1, n) for _ in range(CONSULTAS)]
    else:
        codigos = [n + rnd.randint(1, n) for _ in range(CONSULTAS)]
    lista, dados = base_v1(n), base_v2(n)

    ChaveContada.examinados = 0
    for c in codigos:
        p1.buscar_indice_carregador(lista, ChaveContada(c))
    base = ChaveContada.examinados / CONSULTAS

    ChaveContada.examinados = 0
    for c in codigos:
        p2.buscar_carregador(dados, ChaveContada(c))
    otim = ChaveContada.examinados / CONSULTAS
    return base, otim


def contar_ordenacao(n, ordem):
    lista = [CarregadorContado(codigo=i, potencia_kw=p)
             for i, p in enumerate(potencias(n, ordem), start=1)]

    CarregadorContado.leituras = 0
    p1.insertion_sort_carregadores(lista)
    base = CarregadorContado.leituras // 2

    CarregadorContado.leituras = 0
    p2.merge_sort_carregadores(lista)
    otim = CarregadorContado.leituras // 2
    return base, otim


def main():
    linhas = []
    print("| Operação | n | Base (contagem) | Teoria base | "
          "Otimizada (contagem) | Teoria otimizada |")
    print("|---|---:|---:|---:|---:|---:|")
    for n in TAMANHOS:
        log2n = math.log2(n)
        cenarios = [
            ("Busca existente (elementos por busca)",
             contar_busca(n, True), f"~n/2 = {n / 2:.0f}",
             f"<= 1,44·log2 n = {1.44 * log2n:.1f}"),
            ("Busca inexistente (elementos por busca)",
             contar_busca(n, False), f"n = {n}",
             f"<= 1,44·log2 n = {1.44 * log2n:.1f}"),
            ("Ordenação aleatória (comparações)",
             contar_ordenacao(n, "aleatoria"), f"~n²/4 = {n * n / 4:.0f}",
             f"<= n·log2 n = {n * log2n:.0f}"),
            ("Ordenação já ordenada (comparações)",
             contar_ordenacao(n, "ordenada"), f"n-1 = {n - 1}",
             f"<= n·log2 n = {n * log2n:.0f}"),
            ("Ordenação inversa (comparações)",
             contar_ordenacao(n, "inversa"),
             f"n(n-1)/2 = {n * (n - 1) // 2}",
             f"<= n·log2 n = {n * log2n:.0f}"),
        ]
        for nome, (base, otim), teoria_b, teoria_o in cenarios:
            linhas.append([nome, n, f"{base:.1f}", teoria_b,
                           f"{otim:.1f}", teoria_o])
            print(f"| {nome} | {n} | {base:,.1f} | {teoria_b} | "
                  f"{otim:,.1f} | {teoria_o} |")

    with open(os.path.join(RAIZ, "contagens.csv"), "w",
              newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["operacao", "registros", "base_contagem", "teoria_base",
                    "otimizada_contagem", "teoria_otimizada"])
        w.writerows(linhas)


if __name__ == "__main__":
    main()
