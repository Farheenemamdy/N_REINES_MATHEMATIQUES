"""
Solveur SAT de type DPLL : propagation unitaire avec deux littéraux surveillés,
décisions et retour en arrière.
"""


class SolveurSAT:
    def __init__(self, nb_vars, clauses):
        self.nb_vars = nb_vars
        self.clauses = []
        self.valeur = [None] * (nb_vars + 1)
        self.piste = []
        self.tete = 0
        self.surveillants = {l: [] for v in range(1, nb_vars + 1) for l in (v, -v)}
        self.insatisfiable = False
        self.positives = []

        a_affecter = []
        for clause in clauses:
            clause = list(dict.fromkeys(clause))
            if len(clause) == 0:
                self.insatisfiable = True
            elif len(clause) == 1:
                a_affecter.append(clause[0])
            else:
                indice = len(self.clauses)
                self.clauses.append(clause)
                if all(l > 0 for l in clause):
                    self.positives.append(clause)
                self.surveillants[clause[0]].append(indice)
                self.surveillants[clause[1]].append(indice)
        for l in a_affecter:
            if self.val(l) is False:
                self.insatisfiable = True
            elif self.val(l) is None:
                self.affecter(l)

    def val(self, l):
        """Valeur du littéral l : True, False ou None (variable libre)."""
        v = self.valeur[abs(l)]
        if v is None:
            return None
        return v if l > 0 else (not v)

    def affecter(self, l):
        """Rend le littéral l vrai."""
        self.valeur[abs(l)] = l > 0
        self.piste.append(l)

    def defaire(self, position):
        """Annule toutes les affectations faites après `position`."""
        while len(self.piste) > position:
            self.valeur[abs(self.piste.pop())] = None
        self.tete = min(self.tete, position)

    # Propagation unitaire
    def propager(self):
        """Renvoie False s'il y a un conflit, True sinon."""
        while self.tete < len(self.piste):
            vrai = self.piste[self.tete]
            self.tete += 1
            faux = -vrai
            liste = self.surveillants[faux]
            i = j = 0
            while i < len(liste):
                ci = liste[i]
                i += 1
                c = self.clauses[ci]
                if c[0] == faux:
                    c[0], c[1] = c[1], c[0]
                if self.val(c[0]) is True:
                    liste[j] = ci
                    j += 1
                    continue
                for k in range(2, len(c)):
                    if self.val(c[k]) is not False:
                        c[1], c[k] = c[k], c[1]
                        self.surveillants[c[1]].append(ci)
                        break
                else:
                    liste[j] = ci
                    j += 1
                    if self.val(c[0]) is False:
                        while i < len(liste):
                            liste[j] = liste[i]
                            j += 1
                            i += 1
                        del liste[j:]
                        return False
                    self.affecter(c[0])
            del liste[j:]
        return True

    def choisir_variable(self):
        """Choisit une variable libre dans la clause positive non satisfaite la plus courte."""
        meilleure, mini = None, None
        for c in self.positives:
            libres = []
            for l in c:
                v = self.valeur[l]
                if v is True:
                    libres = None
                    break
                if v is None:
                    libres.append(l)
            if libres and (mini is None or len(libres) < mini):
                meilleure, mini = libres[0], len(libres)
                if mini == 2:
                    break
        if meilleure is not None:
            return meilleure
        for v in range(1, self.nb_vars + 1):
            if self.valeur[v] is None:
                return v
        return None

    # Boucle principale : décision, propagation, retour en arrière
    def resoudre(self):
        """Renvoie la liste des variables vraies si la CNF est satisfiable, sinon None."""
        if self.insatisfiable or not self.propager():
            return None
        pile = []
        while True:
            v = self.choisir_variable()
            if v is None:
                return [x for x in range(1, self.nb_vars + 1) if self.valeur[x]]
            # pile : [taille de la piste, variable, deuxième essai déjà fait]
            pile.append([len(self.piste), v, False])
            self.affecter(v)
            while not self.propager():
                while pile and pile[-1][2]:
                    self.defaire(pile.pop()[0])
                if not pile:
                    return None
                derniere = pile[-1]
                self.defaire(derniere[0])
                derniere[2] = True
                self.affecter(-derniere[1])


def resoudre(nb_vars, clauses):
    """Une solution (liste des variables vraies) ou None si insatisfiable."""
    return SolveurSAT(nb_vars, clauses).resoudre()


def toutes_les_solutions(nb_vars, clauses, variables_utiles=None):
    """Énumère toutes les solutions (générateur)."""
    clauses = [list(c) for c in clauses]
    while True:
        modele = resoudre(nb_vars, clauses)
        if modele is None:
            return
        yield modele
        vraies = modele if variables_utiles is None else [v for v in modele if v in variables_utiles]
        clauses.append([-v for v in vraies])


def resoudre_avec_pysat(nb_vars, clauses):
    """Variante avec un solveur industriel (nécessite : pip install python-sat)."""
    from pysat.solvers import Glucose3
    with Glucose3(bootstrap_with=clauses) as s:
        if not s.solve():
            return None
        return [l for l in s.get_model() if l > 0]
