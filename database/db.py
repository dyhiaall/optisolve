import sqlite3
import json
from contextlib import contextmanager
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).parent / "historique.db"
CHAMPS_JSON = ("coefficients", "contraintes", "seconds_membres", "solution", "signes")


@contextmanager
def connecter():
    connexion = sqlite3.connect(DB_PATH)
    connexion.row_factory = sqlite3.Row
    try:
        with connexion:
            yield connexion
    finally:
        connexion.close()


def initialiser_base():
    with connecter() as cx:
        cx.execute("""CREATE TABLE IF NOT EXISTS problemes (
            id INTEGER PRIMARY KEY AUTOINCREMENT, date_creation TEXT, sens TEXT,
            nombre_variables INTEGER, coefficients TEXT, contraintes TEXT,
            seconds_membres TEXT, solution TEXT, valeur_objectif REAL,
            statut TEXT, signes TEXT, iterations INTEGER, temps REAL)""")
        # Mise à niveau d'une ancienne base sans perdre les données
        existantes = {l["name"] for l in cx.execute("PRAGMA table_info(problemes)")}
        for nom, type_ in (("signes", "TEXT"), ("iterations", "INTEGER"), ("temps", "REAL")):
            if nom not in existantes:
                cx.execute(f"ALTER TABLE problemes ADD COLUMN {nom} {type_}")


def enregistrer_probleme(sens, c, A, b, signes, resultat):
    with connecter() as cx:
        cx.execute("""INSERT INTO problemes (date_creation, sens, nombre_variables,
            coefficients, contraintes, seconds_membres, solution, valeur_objectif,
            statut, signes, iterations, temps) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
            (datetime.now().strftime("%d/%m/%Y %H:%M"), sens, len(c), json.dumps(c),
             json.dumps(A), json.dumps(b), json.dumps(resultat["solution"]),
             resultat["objectif"], resultat["statut"],
             json.dumps(signes, ensure_ascii=False),
             resultat["iterations"], resultat["temps"]))


def _convertir(ligne):
    p = dict(ligne)
    for champ in CHAMPS_JSON:
        p[champ] = json.loads(p[champ]) if p[champ] else None
    if not p["signes"]:
        p["signes"] = ["≤"] * len(p["seconds_membres"])
    return p


def obtenir_historique():
    with connecter() as cx:
        return [_convertir(l) for l in cx.execute("SELECT * FROM problemes ORDER BY id DESC")]


def obtenir_probleme(identifiant):
    with connecter() as cx:
        ligne = cx.execute("SELECT * FROM problemes WHERE id = ?", (identifiant,)).fetchone()
    return _convertir(ligne) if ligne else None


def supprimer_probleme(identifiant):
    with connecter() as cx:
        cx.execute("DELETE FROM problemes WHERE id = ?", (identifiant,))
