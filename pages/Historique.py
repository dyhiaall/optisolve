import streamlit as st
from database.db import obtenir_historique, supprimer_probleme
from i18n import tr, nombre, duree

st.title(tr("historique"))
historique = obtenir_historique()
if not historique:
    st.info(tr("vide"))

PAR_PAGE = 10
if len(historique) > PAR_PAGE:
    page = st.number_input("Page", 1, (len(historique) - 1) // PAR_PAGE + 1)
    historique = historique[(page - 1) * PAR_PAGE: page * PAR_PAGE]

for p in historique:
    i = p["id"]
    with st.expander(f"#{i} | {p['date_creation']} | {p['nombre_variables']} × {len(p['seconds_membres'])}"):
        st.write(f"**{tr('sens')} :** {tr('max' if p['sens'] == 'Maximisation' else 'min')}")
        st.write(f"**{tr('valeur_z')} :** {nombre(p['valeur_objectif'])}")
        if p["iterations"] is not None:
            st.write(f"**{tr('iterations')} :** {p['iterations']} | **{tr('temps')} :** {duree(p['temps'])}")
        col1, col2 = st.columns(2)
        if col1.button(tr("recharger"), key=f"voir_{i}", type="primary", width="stretch"):
            st.session_state.a_recharger = i
            st.switch_page("pages/1_Resolution.py")
        with col2.popover(tr("supprimer"), width="stretch"):
            if st.button(tr("confirmer"), key=f"supprimer_{i}"):
                supprimer_probleme(i)
                st.rerun()
