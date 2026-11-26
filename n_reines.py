#!/usr/bin/env python3
"""
Problème des n reines : modélisation en logique propositionnelle,
conversion en CNF, résolution par un solveur SAT.

Utilisation :
    python n_reines.py 8
    python n_reines.py 8 --toutes
    python n_reines.py 4 --explique
    python n_reines.py 8 --dimacs 8.cnf
    python n_reines.py 8 --solveur pysat
"""
import argparse
import sys
import time

from logique import Et, Impl, Non, Ou, Var, en_cnf, en_cnf_avec_etapes
from solveur_sat import resoudre, resoudre_avec_pysat, toutes_les_solutions


# Étape 1 : modélisation, une variable booléenne par case
def numero(i, j, n):
    """Numéro de la variable x(i,j) : une reine en ligne i, colonne j (de 1 à n)."""
    return (i - 1) * n + j


def case_de(num, n):
    """Opération inverse : numéro de variable -> (ligne, colonne)."""
    return (num - 1) // n + 1, (num - 1) % n + 1


def nom_variable(n):
    """Donne le nom « x(i,j) » d'un numéro de variable (pour l'affichage)."""
    return lambda num: "x(%d,%d)" % case_de(num, n)


# Étape 1 : contraintes en logique propositionnelle (formules avec →, ¬, ∨)
def _interdit(case1, case2, n):
    """Formule x(case1) → ¬x(case2) : deux cases qui ne peuvent pas porter une reine ensemble."""
    return Impl(Var(numero(*case1, n)), Non(Var(numero(*case2, n))))


def contrainte_ligne(n):
    """Au plus une reine par ligne : deux cases distinctes d'une même ligne s'excluent."""
    formules = []
    for i in range(1, n + 1):
        for j in range(1, n + 1):
            for k in range(j + 1, n + 1):
                formules.append(_interdit((i, j), (i, k), n))
    return formules


def contrainte_colonne(n):
    """Au plus une reine par colonne."""
    formules = []
    for j in range(1, n + 1):
        for i in range(1, n + 1):
            for k in range(i + 1, n + 1):
                formules.append(_interdit((i, j), (k, j), n))
    return formules


def contrainte_diagonales(n):
    """Au plus une reine par diagonale (i - j ou i + j constant)."""
    formules = []
    for sens in ("descendante", "ascendante"):
        groupes = {}
        for i in range(1, n + 1):
            for j in range(1, n + 1):
                cle = i - j if sens == "descendante" else i + j
                groupes.setdefault(cle, []).append((i, j))
        for cases in groupes.values():
            for a in range(len(cases)):
                for b in range(a + 1, len(cases)):
                    formules.append(_interdit(cases[a], cases[b], n))
    return formules


def contrainte_existence(n):
    """Au moins une reine par ligne et par colonne (clauses positives)."""
    # Les clauses de colonnes sont redondantes mais aident le solveur.
    formules = []
    for i in range(1, n + 1):
        formules.append(Ou(*[Var(numero(i, j, n)) for j in range(1, n + 1)]))
    for j in range(1, n + 1):
        formules.append(Ou(*[Var(numero(i, j, n)) for i in range(1, n + 1)]))
    return formules


# Étape 2 : conversion de chaque formule en CNF
def construire_cnf(n):
    """Convertit toutes les contraintes en CNF."""
    familles = [
        ("lignes", contrainte_ligne(n)),
        ("colonnes", contrainte_colonne(n)),
        ("diagonales", contrainte_diagonales(n)),
        ("existence", contrainte_existence(n)),
    ]
    clauses, stats = [], {}
    for nom, formules in familles:
        avant = len(clauses)
        for f in formules:
            clauses.extend(en_cnf(f))
        stats[nom] = len(clauses) - avant
    return clauses, stats


# Étape 3 (suite) : interprétation de la solution du solveur
def decoder(modele, n):
    """Liste des variables vraies -> liste triée de cases (ligne, colonne) des reines."""
    return sorted(case_de(v, n) for v in modele if 1 <= v <= n * n)


def verifier(reines, n):
    """Vérifie qu'il y a n reines et qu'aucune paire ne se menace."""
    if len(reines) != n:
        return False
    for a in range(len(reines)):
        for b in range(a + 1, len(reines)):
            (i, j), (k, l) = reines[a], reines[b]
            if i == k or j == l or abs(i - k) == abs(j - l):
                return False
    return True


def afficher_echiquier(reines, n):
    """Dessine l'échiquier en texte : ♛ = reine, □ / ■ = cases claires / sombres."""
    pos = set(reines)
    en_tete = "    " + " ".join(f"{j:>2}" for j in range(1, n + 1))
    lignes = [en_tete, "    " + "───" * n]
    for i in range(1, n + 1):
        cases = []
        for j in range(1, n + 1):
            if (i, j) in pos:
                cases.append(" ♛")
            else:
                cases.append(" □" if (i + j) % 2 == 0 else " ■")
        lignes.append(f"{i:>2} │" + "".join(cases))
    return "\n".join(lignes)


def ecrire_dimacs(chemin, nb_vars, clauses):
    """Écrit la CNF au format DIMACS (lisible par n'importe quel solveur SAT)."""
    with open(chemin, "w", encoding="utf-8") as f:
        f.write(f"p cnf {nb_vars} {len(clauses)}\n")
        for c in clauses:
            f.write(" ".join(map(str, c)) + " 0\n")


def expliquer(n):
    """Montre, étape par étape, la conversion en CNF de quelques formules."""
    nom = nom_variable(n)
    a, b = numero(1, 1, n), numero(1, min(2, n), n)
    lettres = lambda num: {1: "p", 2: "q", 3: "r"}[num]
    exemples = [
        ("Contrainte de ligne (x(1,1) → ¬x(1,2))", _interdit((1, 1), (1, min(2, n)), n), nom),
        ("Même idée écrite avec un « non (… et …) » : De Morgan", Non(Et(Var(a), Var(b))), nom),
        ("Existence : au moins une reine sur la ligne 1", Ou(*[Var(numero(1, j, n)) for j in range(1, n + 1)]), nom),
        ("Exemple de cours : p → (q ∧ r)  (distributivité)", Impl(Var(1), Et(Var(2), Var(3))), lettres),
    ]
    for titre, f, noms in exemples:
        print(f"--- {titre} ---")
        _, etapes = en_cnf_avec_etapes(f, noms)
        for nom_etape, texte in etapes:
            print(f"  {nom_etape:<34} {texte}")
        print()


def resoudre_n_reines(n, solveur="interne"):
    """Renvoie (reines, clauses, stats) ; reines = None s'il n'y a pas de solution."""
    # Étape 2 : CNF ; étape 3 : solveur SAT ; décodage en cases
    clauses, stats = construire_cnf(n)
    fonction = resoudre_avec_pysat if solveur == "pysat" else resoudre
    modele = fonction(n * n, clauses)
    reines = None if modele is None else decoder(modele, n)
    return reines, clauses, stats


def main(argv=None):
    p = argparse.ArgumentParser(description="Problème des n reines : logique propositionnelle -> CNF -> SAT")
    p.add_argument("n", help="taille de l'échiquier (entier >= 1)")
    p.add_argument("--toutes", action="store_true", help="énumère et vérifie toutes les solutions")
    p.add_argument("--explique", action="store_true", help="montre la conversion en CNF de quelques contraintes")
    p.add_argument("--dimacs", metavar="FICHIER", help="écrit la CNF au format DIMACS")
    p.add_argument("--solveur", choices=["interne", "pysat"], default="interne", help="solveur SAT à utiliser")
    args = p.parse_args(argv)

    try:
        n = int(args.n)
    except ValueError:
        print(f"Erreur : « {args.n} » n'est pas un entier.")
        return 2
    if n < 1:
        print("Erreur : n doit être supérieur ou égal à 1.")
        return 2

    print(f"=== Problème des n reines : n = {n} (échiquier {n} × {n}) ===")
    if args.explique:
        expliquer(n)

    debut = time.perf_counter()
    reines, clauses, stats = resoudre_n_reines(n, args.solveur)
    duree = time.perf_counter() - debut

    print(f"Variables : {n * n}   |   Clauses CNF : {len(clauses)}  "
          f"({', '.join(f'{k} : {v}' for k, v in stats.items())})")
    if args.dimacs:
        ecrire_dimacs(args.dimacs, n * n, clauses)
        print(f"CNF écrite au format DIMACS dans « {args.dimacs} ».")

    if args.toutes:
        solutions = []
        for modele in toutes_les_solutions(n * n, clauses, set(range(1, n * n + 1))):
            solutions.append(decoder(modele, n))
        valides = sum(verifier(s, n) for s in solutions)
        print(f"Nombre de solutions : {len(solutions)}  (toutes vérifiées : {valides} / {len(solutions)})")
        if solutions:
            print("\nPremière solution :")
            print(afficher_echiquier(solutions[0], n))
        return 0

    if reines is None:
        print(f"\nAucune solution pour n = {n} : le solveur a prouvé que la CNF est insatisfiable.")
        if n in (2, 3):
            print("(C'est le résultat attendu : aucune solution pour n = 2 et n = 3.)")
        return 0

    print(f"\nSolution trouvée en {duree:.3f} s :")
    print(afficher_echiquier(reines, n))
    colonnes = [j for _, j in sorted(reines)]
    print(f"\nReines (ligne, colonne) : {reines}")
    print(f"Colonne de la reine de chaque ligne : {colonnes}")
    print("Vérification indépendante :", "✔ solution valide" if verifier(reines, n) else "✘ ERREUR")
    return 0


if __name__ == "__main__":
    sys.exit(main())
