from pathlib import Path

import streamlit as st
from database.db import initialiser_base
from i18n import LANGUES, tr

st.set_page_config(page_title="OptiSolve", layout="wide")
initialiser_base()

# =====================================================
# STYLE ROSE
# =====================================================
st.markdown("""
<style>
h1, h2, h3 {color: #A95772 !important;}
[data-testid="stSidebar"] {background-color: #F8E9ED;}

/* Liste déroulante de la langue */
[data-testid="stSelectbox"] [role="group"] {
    background-color: #A95772 !important;
    border-color: #A95772 !important;
}
[data-testid="stSelectbox"] input,
[data-testid="stSelectbox"] button,
[data-testid="stSelectbox"] svg {
    color: white !important;
    -webkit-text-fill-color: white !important;
    background-color: transparent !important;
}
[role="option"]:hover {background-color: #F8E9ED !important;}

/* Boutons */
.stButton button, .stDownloadButton button, .stFormSubmitButton button {
    background-color: #A95772 !important;
    border: 1px solid #A95772 !important;
    border-radius: 8px !important;
}
.stButton button *, .stDownloadButton button *, .stFormSubmitButton button * {
    color: white !important;
}
.stButton button:hover, .stDownloadButton button:hover,
.stFormSubmitButton button:hover {
    background-color: #8C4259 !important;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# ECRAN DU CHOIX DE LA LANGUE
# =====================================================
def ecran_langue():
    st.title("OptiSolve")
    st.divider()
    st.header("Choose your language / Choisissez votre langue")
    st.write("Veuillez sélectionner la langue de votre choix "
             "pour commencer à utiliser la plateforme.")

    # Colonne étroite : la liste et le bouton ne prennent qu'un tiers de la page
    petite, _ = st.columns([1, 2])
    with petite:
        choix = st.selectbox("Langue / Language", list(LANGUES), format_func=LANGUES.get)
        st.write("")
        if st.button("Continuer / Continue", width="stretch"):
            st.session_state.langue = choix
            st.rerun()

    st.divider()
    st.caption("OptiSolve | Linear Programming Platform")


# Avant le choix de la langue : aucun menu
if "langue" not in st.session_state:
    st.navigation([st.Page(ecran_langue, title="OptiSolve")], position="hidden").run()
    st.stop()


# =====================================================
# MENU
# =====================================================
st.session_state.langue = st.sidebar.selectbox(
    tr("langue"), list(LANGUES), format_func=LANGUES.get,
    index=list(LANGUES).index(st.session_state.langue))

pages = [
    st.Page("pages/1_Resolution.py", title=tr("resolution")),
    st.Page("pages/Exercices.py", title=tr("entrainement")),
    st.Page("pages/Historique.py", title=tr("historique")),
]

# La page d'accueil est ajoutée si le fichier existe
if (Path(__file__).parent / "pages" / "Accueil.py").exists():
    pages.insert(0, st.Page("pages/Accueil.py", title=tr("accueil"), default=True))

st.navigation(pages).run()