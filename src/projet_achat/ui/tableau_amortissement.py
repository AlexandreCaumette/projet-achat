import streamlit as st

from projet_achat.core.resultats import Resultats


def afficher_tableau_amortissement(resultats: Resultats):
    """
    Affiche le tableau d'amortissement dans l'interface Streamlit.

    Args:
        resultats (ResultatsSimulation): Objet contenant les résultats de la simulation.
    """
    st.subheader("Tableau d'amortissement")

    tab_annuel, tab_mensuel = st.tabs(["Annuel", "Mensuel"])

    with tab_annuel:
        st.dataframe(
            resultats.tableau_amortissement_annuel,
            column_config={
                "annee": st.column_config.NumberColumn("Année"),
                "mensualite": st.column_config.NumberColumn(
                    "Mensualité", format="euro"
                ),
                "mensualite_totale": st.column_config.NumberColumn(
                    "Mensualité totale", format="euro"
                ),
                "interets": st.column_config.NumberColumn("Intérêts", format="euro"),
                "assurance": st.column_config.NumberColumn("Assurance", format="euro"),
                "crd": st.column_config.NumberColumn(
                    "Capital restant dû", format="euro"
                ),
            },
        )

    with tab_mensuel:
        st.dataframe(
            resultats.tableau_amortissement,
            column_config={
                "mensualite": st.column_config.NumberColumn(
                    "Mensualité", format="euro"
                ),
                "mensualite_totale": st.column_config.NumberColumn(
                    "Mensualité totale", format="euro"
                ),
                "interets": st.column_config.NumberColumn("Intérêts", format="euro"),
                "assurance": st.column_config.NumberColumn("Assurance", format="euro"),
                "crd": st.column_config.NumberColumn(
                    "Capital restant dû", format="euro"
                ),
            },
        )
