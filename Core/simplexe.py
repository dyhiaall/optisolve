"""Méthode du Simplexe à deux phases (NumPy), adaptée aux grands problèmes."""
import time
import numpy as np

EPS = 1e-9
MAX_TABLEAUX = 30          # nombre maximal de tableaux conservés
MAX_CELLULES = 2500        # au-delà, les tableaux ne sont plus conservés
SIGNES = {"≤": "<=", "⩽": "<=", "<=": "<=", "≥": ">=", "⩾": ">=", ">=": ">=", "=": "="}


def normaliser_signe(signe):
    signe = str(signe).strip()
    if signe not in SIGNES:
        raise ValueError(f"Signe invalide : {signe}")
    return SIGNES[signe]


def _pivoter(T, i, j):
    T[i] /= T[i, j]
    facteurs = T[:, j].copy()
    facteurs[i] = 0.0
    lignes = np.nonzero(np.abs(facteurs) > EPS)[0]
    T[lignes] -= np.outer(facteurs[lignes], T[i])
    T[np.abs(T) < EPS] = 0.0


def _enregistrer(etat, T, base, noms, phase, entrant=None, sortant=None):
    if entrant is not None:
        etat["iterations"] += 1
    if T.size > MAX_CELLULES or len(etat["historique"]) >= MAX_TABLEAUX:
        etat["tronque"] = True
        return
    etat["historique"].append({
        "tableau": T.tolist(), "base": list(base), "noms_colonnes": list(noms),
        "phase": phase, "variable_entrante": entrant, "variable_sortante": sortant,
    })


def _optimiser(T, base, noms, interdites, phase, etat, limite):
    """La dernière ligne de T est la ligne objectif."""
    degeneres = 0
    autorisees = np.ones(len(noms), dtype=bool)
    autorisees[list(interdites)] = False
    while True:
        z = T[-1, :-1]
        candidats = np.nonzero(autorisees & (z < -EPS))[0]
        if candidats.size == 0:
            return "optimal"
        if etat["iterations"] >= limite:
            return "limite_iterations"
        # Règle de Dantzig (rapide), puis règle de Bland en cas de dégénérescence (anti-cyclage)
        j = candidats[0] if degeneres > 20 else candidats[np.argmin(z[candidats])]
        colonne = T[:-1, j]
        lignes = np.nonzero(colonne > EPS)[0]
        if lignes.size == 0:
            return "non_borne"
        rapports = T[lignes, -1] / colonne[lignes]
        minimum = rapports.min()
        egales = lignes[rapports <= minimum + EPS]
        i = min(egales, key=lambda k: base[k])
        degeneres = degeneres + 1 if minimum <= EPS else 0
        entrant, sortant = noms[j], noms[base[i]]
        _pivoter(T, i, j)
        base[i] = int(j)
        _enregistrer(etat, T, base, noms, phase, entrant, sortant)


def _ligne_objectif(T, base, couts):
    T[-1, :] = 0.0
    T[-1, :len(couts)] = -couts
    for i, k in enumerate(base):
        if abs(T[-1, k]) > EPS:
            T[-1] -= T[-1, k] * T[i]


def simplex(c, A, b, signes=None, sens="Maximisation"):
    debut = time.perf_counter()
    etat = {"historique": [], "iterations": 0, "tronque": False}

    def reponse(statut, **extra):
        return {"statut": statut, "solution": None, "objectif": None,
                "historique": etat["historique"], "iterations": etat["iterations"],
                "historique_tronque": etat["tronque"],
                "temps": time.perf_counter() - debut, **extra}

    try:
        c = np.array(c, dtype=float)
        A = np.array(A, dtype=float)
        b = np.array(b, dtype=float)
        n, m = c.size, b.size
        if n == 0 or m == 0 or A.shape != (m, n):
            raise ValueError("Dimensions du problème incorrectes.")
        if not (np.isfinite(c).all() and np.isfinite(A).all() and np.isfinite(b).all()):
            raise ValueError("Les coefficients doivent être des nombres finis.")
        signes = [normaliser_signe(s) for s in (signes or ["<="] * m)]
        if len(signes) != m:
            raise ValueError("Le nombre de signes est incorrect.")
        maximiser = str(sens).lower().startswith("max")
        couts = c if maximiser else -c

        # Seconds membres positifs
        A2, b2, s2 = A.copy(), b.copy(), signes.copy()
        facteur = np.ones(m)
        for i in range(m):
            if b2[i] < 0:
                A2[i] *= -1
                b2[i] *= -1
                facteur[i] = -1
                s2[i] = {"<=": ">=", ">=": "<=", "=": "="}[s2[i]]

        noms = [f"x{j+1}" for j in range(n)]
        colonnes, base, artificielles = [], [None] * m, []
        for i, s in enumerate(s2):
            if s != "=":
                v = np.zeros(m)
                v[i] = 1 if s == "<=" else -1
                colonnes.append(v)
                noms.append(f"{'e' if s == '<=' else 's'}{i+1}")
                if s == "<=":
                    base[i] = len(noms) - 1
        # Variables artificielles uniquement là où elles sont nécessaires
        for i, s in enumerate(s2):
            if s != "<=":
                v = np.zeros(m)
                v[i] = 1
                colonnes.append(v)
                noms.append(f"a{i+1}")
                base[i] = len(noms) - 1
                artificielles.append(len(noms) - 1)

        complet = np.hstack([A2] + ([np.column_stack(colonnes)] if colonnes else []))
        T = np.vstack([np.column_stack([complet, b2]), np.zeros(len(noms) + 1)])
        limite = max(2000, 50 * (m + n))
        lignes_gardees = list(range(m))

        if artificielles:
            couts1 = np.zeros(len(noms))
            couts1[artificielles] = -1
            _ligne_objectif(T, base, couts1)
            _enregistrer(etat, T, base, noms, 1)
            statut = _optimiser(T, base, noms, artificielles, 1, etat, limite)
            if statut != "optimal":
                return reponse(statut)
            if -T[-1, -1] > 1e-7:
                return reponse("irrealisable")
            # Sortir les artificielles restées dans la base
            redondantes, lignes_redondantes = [], set()
            for i in range(len(base)):
                if base[i] in artificielles:
                    possibles = [j for j in range(len(noms)) if j not in artificielles
                                 and j not in base and abs(T[i, j]) > EPS]
                    if possibles:
                        entrant, sortant = noms[possibles[0]], noms[base[i]]
                        _pivoter(T, i, possibles[0])
                        base[i] = possibles[0]
                        _enregistrer(etat, T, base, noms, 1, entrant, sortant)
                    else:
                        redondantes.append(i)
                        lignes_redondantes.add(int(noms[base[i]][1:]) - 1)
            lignes_gardees = [i for i in range(m) if i not in lignes_redondantes]
            T = np.delete(T, redondantes, axis=0)
            base = [k for i, k in enumerate(base) if i not in redondantes]
            garder = [j for j in range(len(noms)) if j not in artificielles]
            T = T[:, garder + [len(noms)]]
            complet = complet[:, garder]
            base = [garder.index(k) for k in base]
            noms = [noms[j] for j in garder]

        couts2 = np.zeros(len(noms))
        couts2[:n] = couts
        _ligne_objectif(T, base, couts2)
        _enregistrer(etat, T, base, noms, 2)
        statut = _optimiser(T, base, noms, [], 2, etat, limite)
        if statut != "optimal":
            return reponse(statut)

        x = np.zeros(len(noms))
        for i, k in enumerate(base):
            x[k] = T[i, -1]
        solution = x[:n]
        solution[np.abs(solution) < EPS] = 0

        # Prix marginaux (variables duales) : B^T y = c_B
        duales = np.zeros(m)
        try:
            B = complet[np.ix_(lignes_gardees, base)]
            duales[lignes_gardees] = np.linalg.solve(B.T, couts2[base])
            duales *= facteur * (1 if maximiser else -1)
            duales[np.abs(duales) < EPS] = 0
            duales = duales.tolist()
        except np.linalg.LinAlgError:
            duales = None

        return reponse("optimal", solution=solution.tolist(),
                       objectif=float(c @ solution) + 0.0,
                       utilisation=(A @ solution).tolist(), prix_marginaux=duales)
    except (ValueError, TypeError) as erreur:
        return reponse("erreur", message=str(erreur))
