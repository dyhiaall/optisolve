"""Traductions. Ordre : français, anglais."""
import streamlit as st

LANGUES = {"fr": "Français", "en": "English"}
CODES = list(LANGUES)

T = {
 'langue': ('Langue', 'Language'),
 'accueil': ('Accueil', 'Home'),
 'resolution': ('Résolution', 'Solver'),
 'entrainement': ('Entraînement', 'Practice'),
 'historique': ('Historique', 'History'),
 'slogan': ("Plateforme de résolution et d'apprentissage de la programmation linéaire", 'A platform to solve and learn linear programming'),
 'desc_resolution': ('Résolvez de grands problèmes avec la méthode du Simplexe et exportez un rapport PDF.', 'Solve large problems with the Simplex method and export a PDF report.'),
 'desc_entrainement': ('Des exercices progressifs avec correction automatique.', 'Progressive exercises with automatic correction.'),
 'desc_historique': ('Retrouvez vos résolutions enregistrées.', 'Find your saved solutions.'),
 'ouvrir': ('Ouvrir', 'Open'),
 'dimensions': ('Taille du problème', 'Problem size'),
 'nb_variables': ('Nombre de variables', 'Number of variables'),
 'nb_contraintes': ('Nombre de contraintes', 'Number of constraints'),
 'sens': ("Type d'optimisation", 'Optimization type'),
 'max': ('Maximisation', 'Maximization'),
 'min': ('Minimisation', 'Minimization'),
 'saisie': ('Saisie des données', 'Data entry'),
 'aide_saisie': ('Modifiez les cellules. Vous pouvez coller un bloc copié depuis Excel.', 'Edit the cells. You can paste a block copied from Excel.'),
 'objectif': ('Fonction objectif', 'Objective function'),
 'contraintes': ('Contraintes', 'Constraints'),
 'signe': ('Signe', 'Sign'),
 'second_membre': ('Second membre', 'Right-hand side'),
 'importer': ("Importer un fichier d'exercice (Excel, CSV ou texte)", 'Import an exercise file (Excel, CSV or text)'),
 'modele': ('Télécharger les données (CSV)', 'Download data (CSV)'),
 'aleatoire': ('Générer un exemple aléatoire', 'Generate a random example'),
 'resoudre': ('Résoudre le problème', 'Solve the problem'),
 'calcul': ('Calcul en cours...', 'Computing...'),
 'resultats': ('Résultats', 'Results'),
 'statut': ('Statut', 'Status'),
 'optimal': ('Solution optimale trouvée', 'Optimal solution found'),
 'non_borne': ('Problème non borné', 'Unbounded problem'),
 'irrealisable': ('Problème irréalisable', 'Infeasible problem'),
 'limite_iterations': ("Limite d'itérations atteinte", 'Iteration limit reached'),
 'erreur': ('Erreur dans les données', 'Data error'),
 'resolu_en': ('Problème traité en {n} itération(s) et {t}.', 'Problem processed in {n} iteration(s) and {t}.'),
 'iterations': ('Itérations', 'Iterations'),
 'temps': ('Temps de résolution', 'Solving time'),
 'valeur_z': ('Valeur optimale de Z', 'Optimal value of Z'),
 'variable': ('Variable', 'Variable'),
 'valeur': ('Valeur', 'Value'),
 'non_nulles': ('Afficher uniquement les valeurs non nulles', 'Show non-zero values only'),
 'analyse': ('Analyse des contraintes', 'Constraint analysis'),
 'contrainte': ('Contrainte', 'Constraint'),
 'utilise': ('Utilisé', 'Used'),
 'marge': ('Écart', 'Slack'),
 'prix': ('Prix marginal', 'Shadow price'),
 'tableaux': ('Tableaux du Simplexe', 'Simplex tableaux'),
 'tronque': ('Problème volumineux : le détail des tableaux est limité.', 'Large problem: tableau details are limited.'),
 'tableau': ('Tableau', 'Tableau'),
 'entrante': ('Variable entrante', 'Entering variable'),
 'sortante': ('Variable sortante', 'Leaving variable'),
 'base': ('Base', 'Basis'),
 'graphique': ('Représentation graphique', 'Graphical representation'),
 'region': ('Région réalisable et solution optimale', 'Feasible region and optimal solution'),
 'rapport': ('Rapport PDF', 'PDF report'),
 'langue_pdf': ('Langue du rapport PDF', 'PDF report language'),
 'preparer': ('Préparer le PDF', 'Prepare PDF'),
 'telecharger': ('Télécharger le PDF', 'Download PDF'),
 'titre_pdf': ('Rapport de résolution', 'Solution report'),
 'date': ('Date', 'Date'),
 'autres_nulles': ('Les variables non listées valent 0.', 'Variables not listed equal 0.'),
 'vide': ('Aucun problème enregistré.', 'No saved problem.'),
 'supprimer': ('Supprimer', 'Delete'),
 'recharger': ('Recharger', 'Reload'),
 'confirmer': ('Confirmer la suppression', 'Confirm deletion'),
 'facile': ('Facile', 'Easy'),
 'moyen': ('Moyen', 'Medium'),
 'difficile': ('Difficile', 'Hard'),
 'niveau': ('Niveau', 'Level'),
 'exercice': ('Exercice', 'Exercise'),
 'verifier': ('Vérifier mes réponses', 'Check my answers'),
 'note': ('Note', 'Score'),
 'correction': ('Correction', 'Correction'),
 'progression': ('Progression', 'Progress'),
 'format_aide': ('Formats acceptés', 'Accepted formats'),
 'format_texte': ("**Texte (.txt)** : écrivez l'exercice comme sur votre feuille, une ligne pour l'objectif puis une ligne par contrainte. **Excel / CSV** : colonnes x1, x2, ..., signe, rhs ; une ligne par contrainte et la dernière ligne pour l'objectif.", '**Text (.txt)**: write the exercise as on paper, one line for the objective, then one line per constraint. **Excel / CSV**: columns x1, x2, ..., signe, rhs; one row per constraint and the last row for the objective.'),
 'modele_excel': ('Télécharger un modèle Excel', 'Download an Excel template'),
 'modele_txt': ('Télécharger un modèle texte', 'Download a text template'),
 'import_ok': ('Fichier importé : {n} variables et {m} contraintes.', 'File imported: {n} variables and {m} constraints.'),
 'volumineux': ('Problème volumineux : les contraintes complètes ne sont pas recopiées dans ce rapport (voir le fichier de données).', 'Large problem: the full constraints are not copied into this report (see the data file).'),
}


def tr(cle, langue=None):
    langue = langue or st.session_state.get("langue", "fr")
    return T[cle][CODES.index(langue)]


def duree(secondes):
    return f"{secondes*1000:.2f} ms" if secondes < 1 else f"{secondes:.2f} s"


def nombre(v):
    v = 0.0 if abs(v) < 1e-9 else float(v)
    return f"{v:.4f}".rstrip("0").rstrip(".")
