import streamlit as st
from loguru import logger

from projet_achat.core.parametres import Parametres
from projet_achat.ui import (
    formulaire_bien,
    formulaire_evolution,
    formulaire_financement,
    formulaire_possession,
    formulaire_situation,
)


def main():
    st.header("Paramètres de la simulation", icon="🎛️")

    with st.expander(label="Le bien", type="step"):
        dict_bien = formulaire_bien.main()

    with st.expander(label="Le financement", type="step"):
        dict_financement = formulaire_financement.main()

    with st.expander(label="La situation", type="step"):
        dict_situation = formulaire_situation.main()

    with st.expander(label="La possession", type="step"):
        dict_possession = formulaire_possession.main()

    with st.expander(label="L'évolution", type="step"):
        dict_evolution = formulaire_evolution.main()

    parametres = Parametres.from_dict(
        dict_bien | dict_financement | dict_situation | dict_possession | dict_evolution
    )

    try:
        parametres.valider()

        st.session_state.parametres = parametres

        st.success("Paramètres enregistrés !", icon="✅")

    except Exception as error:
        logger.error(error)

        st.error(error)
