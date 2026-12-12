import datetime as dt

import streamlit as st
from loguru import logger

from projet_achat.core.parametres import Parametres
from projet_achat.ui.forms import (
    formulaire_bien,
    formulaire_evolution,
    formulaire_financement,
    formulaire_possession,
    formulaire_situation,
)


def main():
    st.header("Paramètres de la simulation", icon="🎛️")

    dict_tabs = {
        "1. Ma situation": formulaire_situation.main,
        "2. Le bien": formulaire_bien.main,
        "3. Le financement": formulaire_financement.main,
        "4. La possession": formulaire_possession.main,
        "5. L'évolution": formulaire_evolution.main,
    }

    def verifier_affichage_resultats() -> None:
        titre_tab = st.session_state.tab_parametres

        if "tab_parametres_consultes" not in st.session_state:
            st.session_state["tab_parametres_consultes"] = {
                next(iter(dict_tabs.keys()))
            }

        if titre_tab not in st.session_state["tab_parametres_consultes"]:
            logger.info(
                f"Consultation du formulaire '{titre_tab}' pour la première fois."
            )

            st.session_state["tab_parametres_consultes"] |= {titre_tab}

        if not st.session_state["afficher_resultats"] and len(
            st.session_state["tab_parametres_consultes"]
        ) == len(dict_tabs):
            logger.info(
                "Tous les formulaires ont été consultés. Affichage des résultats."
            )

            st.session_state["afficher_resultats"] = True

            st.toast(
                "Les résultats de l'analyse sont disponibles !", icon=":material/info:"
            )

    dict_parametres = {}

    tabs = st.tabs(
        tabs=list(dict_tabs.keys()),
        on_change=verifier_affichage_resultats,
        key="tab_parametres",
    )

    for index_tab, titre_tab in enumerate(dict_tabs.keys()):
        with tabs[index_tab]:
            dict_parametres |= dict_tabs[titre_tab]()

    parametres = Parametres.from_dict(dict_parametres)

    parametres.valider()

    st.session_state.parametres = parametres

    st.toast(
        f"Paramètres enregistrés à {dt.datetime.now().strftime('%H:%M:%S')}",
        icon="✅",
    )
