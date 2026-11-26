# Résolveur du problème des n reines

Premier livrable : placer **n reines** sur un échiquier n × n sans qu'aucune n'en menace une autre,
en suivant la démarche du cours : **logique propositionnelle → CNF → solveur SAT**.

Auteure : Emamdy Noor-E-Ayn· Date de remise : 18 décembre 2026

## Lancer le programme

Python 3 récent (testé avec Python 3.13), **aucune installation nécessaire**.

```bash
python n_reines.py 8                  # une solution pour n = 8, dessinée
python n_reines.py 4                  # idem pour n = 4
python n_reines.py 3                  # aucune solution : le programme le prouve
python n_reines.py 8 --toutes         # énumère et vérifie les 92 solutions
python n_reines.py 4 --explique       # montre la conversion en CNF étape par étape
python n_reines.py 8 --dimacs 8.cnf   # exporte la CNF (format DIMACS) pour un autre solveur
python n_reines.py 8 --solveur pysat  # utilise PySAT à la place du solveur interne (optionnel)
```

Des exemples de sorties se trouvent dans [`exemples_execution.txt`](exemples_execution.txt) (n = 4, 8, 2, 3, 20 et les 92 solutions).

## Les trois étapes de la démarche

### 1. Formalisation (fichier `n_reines.py`)
Une variable booléenne par case : **x(i,j) = « il y a une reine ligne i, colonne j »**, numérotée
`(i − 1) × n + j`. Chaque contrainte est écrite comme une formule avec ∧, ∨, →, ¬ :

| Contrainte | Formule |
|---|---|
| Au plus une reine par **ligne** | pour deux cases (i,j), (i,k) avec j < k : `x(i,j) → ¬x(i,k)` |
| Au plus une reine par **colonne** | pour (i,j), (k,j) avec i < k : `x(i,j) → ¬x(k,j)` |
| Au plus une reine par **diagonale** | même formule pour deux cases de la même diagonale (`i − j` ou `i + j` identique) |
| **Exactement n** reines | « au moins une par ligne » : `x(i,1) ∨ … ∨ x(i,n)`. Avec « au plus une par ligne », cela donne exactement une reine par ligne, donc n reines. (Même clause pour les colonnes : redondante, elle aide le solveur.) |

### 2. Conversion en CNF (fichier `logique.py`)
Les trois étapes du cours, chacune dans sa fonction :
1. `eliminer_implications` : `p → q ≡ ¬p ∨ q`
2. `pousser_negations` : lois de De Morgan et double négation
3. `distribuer` : distributivité du « ou » sur le « et » (donne la liste de clauses)

Une clause est une liste d'entiers (`-5` veut dire « ¬x5 »), le format DIMACS standard.
`python n_reines.py 4 --explique` affiche ces étapes sur des exemples.

### 3. Résolution SAT (fichier `solveur_sat.py`)
Solveur **DPLL** écrit pour le projet : propagation unitaire (deux littéraux surveillés), décisions,
retour en arrière. Heuristique « échouer d'abord » : on branche sur la clause « au moins une reine »
qui a le moins de cases libres. Si la CNF est insatisfiable (n = 2, 3), le solveur le prouve.
La solution est ensuite **décodée** (variables vraies → cases) et **vérifiée indépendamment** du solveur
(`verifier`), puis dessinée.

## Cas particuliers gérés
- n = 1 : une reine, solution triviale. n = 2 et n = 3 : « aucune solution » (CNF insatisfiable).
- Entrée invalide (texte, n < 1) : message d'erreur clair.

## Vérifications et performances
- `python -m pytest -v` : 39 tests (conversion CNF, solveur, solutions valides pour n ≤ 20, nombre
  de solutions : 1, 0, 0, 2, 10, 4, 40, **92** pour n = 1 à 8).
- Temps mesurés (solveur interne) : n = 8 → ~5 ms ; n = 20 → ~0,06 s ; n = 30 → ~0,2 s ; n = 40 → ~0,5 s.

## Structure du dépôt
```
n_reines.py            modélisation, CNF, affichage, programme principal
logique.py             formules et conversion en CNF
solveur_sat.py         solveur SAT (DPLL) + variante PySAT optionnelle
tests/                 tests automatiques
exemples_execution.txt exemples de sorties (n = 4, 8, …)
```
