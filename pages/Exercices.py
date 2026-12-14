import streamlit as st
from Core.simplexe import simplex
from i18n import tr, nombre

# (niveau, sens, objectif, A, signe, b) : la correction est calculée par le solveur
EXERCICES = [
    ("facile", "max", [3, 2], [[1, 1], [1, 0], [0, 1]], "≤", [4, 2, 3]),
    ("facile", "max", [5, 4], [[1, 1], [2, 1]], "≤", [5, 8]),
    ("facile", "min", [3, 2], [[1, 1], [2, 1]], "≥", [4, 6]),
    ("moyen", "max", [4, 6], [[2, 1], [1, 2]], "≤", [8, 8]),
    ("moyen", "min", [2, 3], [[1, 1], [1, 2]], "≥", [6, 8]),
    ("moyen", "min", [5, 4], [[1, 1], [2, 1]], "≥", [5, 8]),
    ("difficile", "max", [5, 4, 3], [[1, 1, 1], [2, 1, 0], [0, 1, 2]], "≤", [10, 12, 12]),
    ("difficile", "max", [3, 5, 4], [[1, 1, 1], [2, 1, 0], [0, 1, 2]], "≤", [8, 10, 8]),
    ("difficile", "min", [3, 2, 4], [[1, 1, 1], [2, 1, 1]], "≥", [6, 8]),
]


def expression(v):
    return " + ".join(f"{'' if k == 1 else k}x_{j+1}" for j, k in enumerate(v) if k)


notes = st.session_state.setdefault("notes", {})
st.title(tr("entrainement"))
st.progress(len(notes) / len(EXERCICES), text=f"{tr('progression')} : {len(notes)}/{len(EXERCICES)}")

niveau = st.radio(tr("niveau"), ["facile", "moyen", "difficile"], horizontal=True,
                  format_func=lambda v, l=st.session_state.langue: tr(v, l))

for k, (niv, sens, c, A, s, b) in enumerate(EXERCICES, 1):
    if niv != niveau:
        continue
    r = simplex(c, A, b, [s] * len(b), sens)
    with st.container(border=True):
        st.subheader(f"{tr('exercice')} {k}")
        st.latex(rf"\{sens}\ Z = {expression(c)}")
        symbole = r"\leq" if s == "≤" else r"\geq"
        lignes = [f"{expression(l)} {symbole} {v}" for l, v in zip(A, b)]
        lignes.append(",".join(f"x_{j+1}" for j in range(len(c))) + r"\geq 0")
        st.latex(r"\begin{cases}" + r"\\".join(lignes) + r"\end{cases}")
        with st.form(f"ex_{k}"):
            colonnes = st.columns(len(c) + 1)
            reponses = [colonnes[j].number_input(f"x{j+1}", value=0.0, key=f"r{k}_{j}", format="%.4f")
                        for j in range(len(c))]
            z = colonnes[-1].number_input("Z", value=0.0, key=f"z{k}", format="%.4f")
            envoyer = st.form_submit_button(tr("verifier"), type="primary")
        if envoyer:
            # Une réponse différente mais réalisable et optimale est aussi acceptée
            membres = [sum(a * x for a, x in zip(l, reponses)) for l in A]
            realisable = min(reponses) >= -0.01 and all(
                (v <= bi + 0.01) if s == "≤" else (v >= bi - 0.01) for v, bi in zip(membres, b))
            optimale = realisable and abs(sum(a * x for a, x in zip(c, reponses)) - r["objectif"]) < 0.05
            justes = [optimale or abs(x - y) < 0.01 for x, y in zip(reponses, r["solution"])]
            justes.append(abs(z - r["objectif"]) < 0.01)
            notes[k] = round(20 * sum(justes) / len(justes), 2)
            st.rerun()
        if k in notes:
            st.metric(tr("note"), f"{notes[k]}/20")
            with st.expander(tr("correction")):
                st.write(", ".join(f"x{j+1} = {nombre(v)}" for j, v in enumerate(r["solution"]))
                         + f", Z = {nombre(r['objectif'])}")
                st.write(f"{tr('iterations')} : {r['iterations']}")
