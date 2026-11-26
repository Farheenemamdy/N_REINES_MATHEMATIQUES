"""
Formules de la logique propositionnelle et conversion en CNF.

Une formule est un tuple : ("var", k), ("non", f), ("et", [f, ...]),
("ou", [f, ...]), ("imp", f, g) ou ("equi", f, g).
Une CNF est une liste de clauses ; une clause est une liste d'entiers non nuls
(format DIMACS : -5 désigne la négation de la variable 5).
"""


def Var(numero):
    return ("var", numero)


def Non(f):
    return ("non", f)


def Et(*formules):
    return ("et", list(formules))


def Ou(*formules):
    return ("ou", list(formules))


def Impl(f, g):
    return ("imp", f, g)


def Equi(f, g):
    return ("equi", f, g)


def afficher(f, nom_var=lambda n: f"x{n}"):
    """Renvoie la formule sous forme de texte, par exemple « (¬x1 ∨ x2) »."""
    t = f[0]
    if t == "var":
        return nom_var(f[1])
    if t == "non":
        return "¬" + afficher(f[1], nom_var)
    if t in ("et", "ou"):
        signe = " ∧ " if t == "et" else " ∨ "
        return "(" + signe.join(afficher(g, nom_var) for g in f[1]) + ")"
    signe = " → " if t == "imp" else " ↔ "
    return "(" + afficher(f[1], nom_var) + signe + afficher(f[2], nom_var) + ")"


# CNF, étape 1 : éliminer → et ↔
def eliminer_implications(f):
    """Remplace p → q par ¬p ∨ q et p ↔ q par (¬p ∨ q) ∧ (¬q ∨ p)."""
    t = f[0]
    if t == "var":
        return f
    if t == "non":
        return Non(eliminer_implications(f[1]))
    if t in ("et", "ou"):
        return (t, [eliminer_implications(g) for g in f[1]])
    p = eliminer_implications(f[1])
    q = eliminer_implications(f[2])
    if t == "imp":
        return Ou(Non(p), q)
    if t == "equi":
        return Et(Ou(Non(p), q), Ou(Non(q), p))
    raise ValueError(f"Connecteur inconnu : {t}")


# CNF, étape 2 : lois de De Morgan et double négation
def pousser_negations(f, negatif=False):
    """Descend les négations jusqu'aux variables (De Morgan, double négation)."""
    t = f[0]
    if t == "var":
        return Non(f) if negatif else f
    if t == "non":
        return pousser_negations(f[1], not negatif)
    if t in ("et", "ou"):
        if negatif:
            t = "ou" if t == "et" else "et"
        return (t, [pousser_negations(g, negatif) for g in f[1]])
    raise ValueError("Appelle d'abord eliminer_implications()")


# CNF, étape 3 : distributivité du « ou » sur le « et »
def distribuer(f):
    """Distribue le « ou » sur le « et » ; entrée en NNF, sortie : liste de clauses."""
    t = f[0]
    if t == "var":
        return [[f[1]]]
    if t == "non":
        return [[-f[1][1]]]
    if t == "et":
        clauses = []
        for g in f[1]:
            clauses.extend(distribuer(g))
        return clauses
    if t == "ou":
        resultat = [[]]
        for g in f[1]:
            cnf_g = distribuer(g)
            resultat = [a + b for a in resultat for b in cnf_g]
        return resultat
    raise ValueError(f"Formule inattendue : {f}")


def nettoyer(clauses):
    """Retire les littéraux et clauses en double, ainsi que les clauses tautologiques."""
    vues, resultat = set(), []
    for c in clauses:
        sans_doublon = sorted(set(c), key=abs)
        if any(-l in sans_doublon for l in sans_doublon):
            continue
        cle = tuple(sans_doublon)
        if cle not in vues:
            vues.add(cle)
            resultat.append(list(cle))
    return resultat


def en_cnf(f):
    """Pipeline complet : formule quelconque -> CNF (liste de clauses)."""
    return nettoyer(distribuer(pousser_negations(eliminer_implications(f))))


def en_cnf_avec_etapes(f, nom_var=lambda n: f"x{n}"):
    """Comme en_cnf(), mais renvoie aussi le texte de chaque étape (pour l'oral)."""
    e0 = f
    e1 = eliminer_implications(e0)
    e2 = pousser_negations(e1)
    cnf = nettoyer(distribuer(e2))
    etapes = [
        ("Formule de départ", afficher(e0, nom_var)),
        ("1. Élimination des implications", afficher(e1, nom_var)),
        ("2. De Morgan / double négation", afficher(e2, nom_var)),
        ("3. Distributivité -> CNF", " ∧ ".join(
            "(" + " ∨ ".join(("¬" if l < 0 else "") + nom_var(abs(l)) for l in c) + ")"
            for c in cnf)),
    ]
    return cnf, etapes
