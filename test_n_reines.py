"""Tests automatiques : lancer avec   python -m pytest -v   (ou   python tests/test_n_reines.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest

from logique import Equi, Et, Impl, Non, Ou, Var, en_cnf
from n_reines import construire_cnf, decoder, numero, case_de, resoudre_n_reines, verifier
from solveur_sat import resoudre, toutes_les_solutions


def test_implication():
    assert en_cnf(Impl(Var(1), Var(2))) == [[-1, 2]]


def test_de_morgan():
    assert en_cnf(Non(Et(Var(1), Var(2)))) == [[-1, -2]]
    assert en_cnf(Non(Ou(Var(1), Var(2)))) == [[-1], [-2]]


def test_double_negation():
    assert en_cnf(Non(Non(Var(3)))) == [[3]]


def test_distributivite():
    assert sorted(en_cnf(Impl(Var(1), Et(Var(2), Var(3))))) == [[-1, 2], [-1, 3]]


def test_equivalence():
    assert sorted(en_cnf(Equi(Var(1), Var(2)))) == [[-2, 1], [-1, 2]] or sorted(en_cnf(Equi(Var(1), Var(2)))) == [[-1, 2], [1, -2]]


def test_clause_tautologique_supprimee():
    assert en_cnf(Ou(Var(1), Non(Var(1)))) == []


def test_solveur_satisfiable():
    modele = resoudre(3, [[1, 2], [-1, 3], [-2, -3]])
    assert modele is not None
    vraies = set(modele)
    for clause in [[1, 2], [-1, 3], [-2, -3]]:
        assert any((l in vraies) if l > 0 else (-l not in vraies) for l in clause)


def test_solveur_insatisfiable():
    assert resoudre(2, [[1], [-1, 2], [-2]]) is None
    assert resoudre(1, [[]]) is None


def test_comptage_modeles():
    assert len(list(toutes_les_solutions(2, [[1, 2]]))) == 3


def test_numerotation():
    assert numero(1, 1, 4) == 1 and numero(2, 3, 4) == 7 and numero(4, 4, 4) == 16
    for n in (4, 8):
        for i in range(1, n + 1):
            for j in range(1, n + 1):
                assert case_de(numero(i, j, n), n) == (i, j)


@pytest.mark.parametrize("n", [2, 3])
def test_pas_de_solution(n):
    reines, _, _ = resoudre_n_reines(n)
    assert reines is None


@pytest.mark.parametrize("n", [1, 4] + list(range(5, 21)))
def test_solution_existe_et_valide(n):
    reines, _, _ = resoudre_n_reines(n)
    assert reines is not None and verifier(reines, n)


@pytest.mark.parametrize("n,attendu", [(1, 1), (2, 0), (3, 0), (4, 2), (5, 10), (6, 4), (7, 40), (8, 92)])
def test_nombre_de_solutions(n, attendu):
    clauses, _ = construire_cnf(n)
    solutions = [decoder(m, n) for m in toutes_les_solutions(n * n, clauses, set(range(1, n * n + 1)))]
    assert len(solutions) == attendu
    assert all(verifier(s, n) for s in solutions)
    assert len({tuple(s) for s in solutions}) == attendu


def test_verifier_detecte_les_erreurs():
    assert not verifier([(1, 1), (1, 2)], 2)
    assert not verifier([(1, 1), (2, 1)], 2)
    assert not verifier([(1, 1), (2, 2)], 2)
    assert not verifier([(1, 1)], 4)


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))
