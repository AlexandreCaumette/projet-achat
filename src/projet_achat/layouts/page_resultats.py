import streamlit as st

from projet_achat.core.simulation import simuler
from projet_achat.ui.comparaison import afficher_comparaison
from projet_achat.ui.graphiques import afficher_graphiques
from projet_achat.ui.metriques import afficher_metriques
from projet_achat.ui.tableau_amortissement import afficher_tableau_amortissement


def main():
    if "parametres" not in st.session_state:
        st.error("Veuillez d'abord remplir les paramètres dans la page précédente.")
        return

    parametres = st.session_state.parametres

    with st.spinner(show_time=True, text="Simulation en cours..."):
        resultats = simuler(parametres)

    tab_metriques, tab_amortissement, tab_graphiques, tab_comparaison = st.tabs(
        [
            "🎯 Métriques",
            "📊 Tableau d'amortissement",
            "📈 Graphiques",
            "🆚 Comparaison",
        ]
    )

    with tab_metriques:
        afficher_metriques(resultats)

    with tab_amortissement:
        afficher_tableau_amortissement(resultats)

    with tab_graphiques:
        afficher_graphiques(resultats)

    with tab_comparaison:
        afficher_comparaison(resultats)
