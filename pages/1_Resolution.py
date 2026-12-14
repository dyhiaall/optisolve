import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

from Core.simplexe import simplex
from database.db import enregistrer_probleme, obtenir_probleme
from i18n import LANGUES, tr, duree, nombre
from importation import MAX_TAILLE, lire_fichier, modele_excel, MODELE_TEXTE
from rapport.pdf import generer_rapport_pdf
from visualisation.graphique import creer_graphique

SYMBOLES = {"<=": "≤", ">=": "≥", "=": "=", "≤": "≤", "≥": "≥"}
etat = st.session_state


def tableau_vide(m, n):
    df = pd.DataFrame(0.0, index=[f"C{i+1}" for i in range(m)],
                      columns=[f"x{j+1}" for j in range(n)])
    df["signe"] = "≤"
    df["rhs"] = 0.0
    obj = pd.DataFrame(0.0, index=["Z"], columns=[f"x{j+1}" for j in range(n)])
    return df, obj


def charger(c, A, b, signes):
    df, obj = tableau_vide(len(b), len(c))
    df.iloc[:, :len(c)] = np.array(A, dtype=float)
    df["signe"] = [SYMBOLES[str(s).strip()] for s in signes]
    df["rhs"] = np.array(b, dtype=float)
    obj.iloc[0] = np.array(c, dtype=float)
    etat.donnees = (df, obj)
    etat.nb_n, etat.nb_m = len(c), len(b)
    etat.version = etat.get("version", 0) + 1
    etat.pop("resultat", None)


if "donnees" not in etat:
    charger([3, 2], [[1, 1], [1, 0]], [4, 2], ["≤", "≤"])
# Conserver les tailles quand on change de page
etat.nb_n = etat.get("nb_n", etat.donnees[1].shape[1])
etat.nb_m = etat.get("nb_m", len(etat.donnees[0]))

identifiant = etat.pop("a_recharger", None)
if identifiant is not None:
    p = obtenir_probleme(identifiant)
    if p:
        charger(p["coefficients"], p["contraintes"], p["seconds_membres"], p["signes"])
        etat.sens = p["sens"]

st.title(tr("resolution"))

# ---------------- Import d'un fichier d'exercice ----------------
fichier = st.file_uploader(tr("importer"), type=["xlsx", "csv", "txt"])
with st.expander(tr("format_aide")):
    st.markdown(tr("format_texte"))
    st.code(MODELE_TEXTE, language=None)
    m1, m2 = st.columns(2)
    m1.download_button(tr("modele_excel"), modele_excel(), "modele_optisolve.xlsx", width="stretch")
    m2.download_button(tr("modele_txt"), MODELE_TEXTE, "modele_optisolve.txt", width="stretch")

if fichier is not None and etat.get("fichier_lu") != fichier.file_id:
    try:
        c, A, b, signes, sens_lu = lire_fichier(fichier.name, fichier.getvalue(), etat.langue)
        charger(c, A, b, signes)
        if sens_lu:
            etat.sens = sens_lu
        etat.fichier_lu = fichier.file_id
        etat.message_import = (len(c), len(b))
        st.rerun()
    except ValueError as erreur:
        st.error(f"{tr('erreur')} : {erreur}")
if "message_import" in etat:
    n_lu, m_lu = etat.pop("message_import")
    st.success(tr("import_ok").format(n=n_lu, m=m_lu))

# ---------------- Taille ----------------
st.header(tr("dimensions"))
col_n, col_m = st.columns(2)
n = int(col_n.number_input(tr("nb_variables"), 1, MAX_TAILLE, key="nb_n"))
m = int(col_m.number_input(tr("nb_contraintes"), 1, MAX_TAILLE, key="nb_m"))


def exemple():
    rng = np.random.default_rng()
    n, m = etat.nb_n, etat.nb_m
    charger(rng.integers(1, 20, n), rng.integers(1, 10, (m, n)),
            rng.integers(50, 500, m), ["≤"] * m)


st.button(tr("aleatoire"), key="aleatoire", on_click=exemple)

df, obj = etat.donnees
if df.shape != (m, n + 2):
    nouveau, nouvel_obj = tableau_vide(m, n)
    k, l = min(m, len(df)), min(n, obj.shape[1])
    nouveau.iloc[:k, :l] = df.iloc[:k, :l].to_numpy()
    nouveau.iloc[:k, n:] = df.iloc[:k, -2:].to_numpy()
    nouvel_obj.iloc[0, :l] = obj.iloc[0, :l].to_numpy()
    etat.donnees = df, obj = nouveau, nouvel_obj
    etat.version += 1
    etat.pop("resultat", None)

# ---------------- Saisie ----------------
etat.sens = etat.get("sens", "Maximisation")
sens = st.radio(tr("sens"), ["Maximisation", "Minimisation"], horizontal=True, key="sens",
                format_func=lambda s, l=etat.langue: tr("max" if s == "Maximisation" else "min", l))
st.header(tr("saisie"))
st.caption(tr("aide_saisie"))

# Le formulaire évite de recharger la page à chaque cellule modifiée
with st.form(f"saisie_{etat.version}"):
    st.subheader(tr("objectif"))
    obj_saisi = st.data_editor(obj, key=f"obj_{etat.version}", width="stretch")
    st.subheader(tr("contraintes"))
    df_saisi = st.data_editor(
        df, key=f"df_{etat.version}", width="stretch",
        column_config={
            "signe": st.column_config.SelectboxColumn(tr("signe"), options=["≤", "≥", "="], required=True),
            "rhs": st.column_config.NumberColumn(tr("second_membre"), required=True)})
    lancer = st.form_submit_button(tr("resoudre"), type="primary", width="stretch")

if lancer:
    # Mémoriser la saisie (conservée si on change de page ou de langue)
    etat.donnees = (df_saisi, obj_saisi)
    etat.version += 1
    if df_saisi.isna().any().any() or obj_saisi.isna().any().any():
        etat.pop("resultat", None)
        st.error(tr("erreur"))
    else:
        c = obj_saisi.iloc[0].astype(float).tolist()
        A = df_saisi.iloc[:, :n].astype(float).values.tolist()
        b = df_saisi["rhs"].astype(float).tolist()
        signes = df_saisi["signe"].tolist()
        with st.spinner(tr("calcul")):
            r = simplex(c, A, b, signes, sens)
        etat.resultat = dict(r=r, c=c, A=A, b=b, signes=signes, sens=sens)
        etat.pop("pdf", None)
        if r["statut"] == "optimal":
            enregistrer_probleme(sens, c, A, b, signes, r)
        st.rerun()

df, obj = etat.donnees
export = df.copy()
export.loc["Z"] = list(obj.iloc[0]) + ["=", 0.0]
st.download_button(tr("modele"), export.to_csv(index=False), "optisolve.csv", "text/csv")

# ---------------- Résultats ----------------
if "resultat" not in etat:
    st.stop()
d = etat.resultat
r, c, A, b, signes = d["r"], d["c"], d["A"], d["b"], d["signes"]
st.divider()
st.header(tr("resultats"))
(st.success if r["statut"] == "optimal" else st.error)(tr(r["statut"]))
st.info(tr("resolu_en").format(n=r["iterations"], t=duree(r["temps"])))

k1, k2, k3 = st.columns(3)
k1.metric(tr("iterations"), r["iterations"])
k2.metric(tr("temps"), duree(r["temps"]))
k3.metric(tr("valeur_z"), nombre(r["objectif"]) if r["statut"] == "optimal" else "—")

graphe = r["statut"] == "optimal" and len(c) == 2 and len(b) <= 15


def figure(langue):
    return creer_graphique(A, b, c, r["solution"], r["objectif"], signes, langue)


if r["statut"] == "optimal":
    sol = pd.DataFrame({tr("variable"): [f"x{j+1}" for j in range(len(c))],
                        tr("valeur"): r["solution"]})
    if st.checkbox(tr("non_nulles"), value=len(c) > 20):
        sol = sol[sol[tr("valeur")].abs() > 1e-9]
    st.dataframe(sol, hide_index=True, width="stretch")

    st.subheader(tr("analyse"))
    analyse = {tr("contrainte"): [f"C{i+1}" for i in range(len(b))],
               tr("utilise"): r["utilisation"], tr("signe"): signes,
               tr("second_membre"): b,
               tr("marge"): [abs(x - y) for x, y in zip(b, r["utilisation"])]}
    if r["prix_marginaux"] is not None:
        analyse[tr("prix")] = r["prix_marginaux"]
    st.dataframe(pd.DataFrame(analyse), hide_index=True, width="stretch")

    if graphe:
        st.subheader(tr("graphique"))
        f = figure(etat.langue)
        st.pyplot(f)
        plt.close(f)

if r["historique"]:
    with st.expander(tr("tableaux")):
        if r["historique_tronque"]:
            st.caption(tr("tronque"))
        for k, e in enumerate(r["historique"], 1):
            st.markdown(f"**{tr('tableau')} {k}** (Phase {e['phase']})")
            if e["variable_entrante"]:
                st.write(f"{tr('entrante')} : {e['variable_entrante']} | {tr('sortante')} : {e['variable_sortante']}")
            t = pd.DataFrame(e["tableau"], columns=e["noms_colonnes"] + ["RHS"])
            t.insert(0, tr("base"), [e["noms_colonnes"][i] for i in e["base"]] + ["Z"])
            st.dataframe(t, hide_index=True, width="stretch")
elif r["historique_tronque"]:
    st.caption(tr("tronque"))

# ---------------- PDF ----------------
st.divider()
st.header(tr("rapport"))
langue_pdf = st.selectbox(tr("langue_pdf"), list(LANGUES), format_func=LANGUES.get,
                          index=list(LANGUES).index(etat.langue))
if st.button(tr("preparer"), key="preparer", width="stretch"):
    f = figure(langue_pdf) if graphe else None
    etat.pdf = (langue_pdf, generer_rapport_pdf(d, langue_pdf, f))
    if f is not None:
        plt.close(f)
if "pdf" in etat and etat.pdf[0] == langue_pdf:
    st.download_button(tr("telecharger"), etat.pdf[1], f"OptiSolve_{langue_pdf}.pdf",
                       "application/pdf", type="primary", width="stretch")
