import streamlit as st

from projet_achat.ui.aide import AIDE


def main() -> dict[str, float]:
    """3. Situation du ménage

    Revenus nets mensuels (ou annuels)
    Charges et crédits existants
    Loyer actuel (pour comparer avec l'achat)
    Épargne disponible et rendement placement (pour le coût d'opportunité)
    """

    with st.expander("Revenus nets mensuels", expanded=True):
        revenus_nets_mensuels = st.slider(
            "Revenus nets mensuels",
            min_value=0.0,
            max_value=5e3,
            value=3e3,
            step=50.0,
            format="euro",
        )

        st.info(AIDE["revenus_nets_mensuels"], icon=":material/info:")

    with st.expander("Crédits en cours", expanded=True):
        credits_en_cours = st.slider(
            "Crédits en cours",
            min_value=0.0,
            max_value=1e4,
            value=500.0,
            step=50.0,
            format="euro",
        )

        st.info(AIDE["credits_en_cours"], icon=":material/info:")

    with st.expander("Charges courantes", expanded=True):
        charges_courantes = st.slider(
            "Charges courantes mensuelles",
            min_value=0.0,
            max_value=1e4,
            value=500.0,
            step=50.0,
            format="euro",
        )

        st.info(AIDE["charges_courantes"], icon=":material/info:")

    with st.expander("Loyer actuel", expanded=True):
        loyer_actuel = st.slider(
            "Loyer actuel mensuel",
            min_value=0.0,
            max_value=5e3,
            value=800.0,
            step=50.0,
            format="euro",
        )

        st.info(AIDE["loyer_actuel"], icon=":material/info:")

    with st.expander("Épargne disponible", expanded=True):
        epargne_disponible = st.slider(
            "Épargne disponible",
            min_value=0.0,
            max_value=2e5,
            value=60_000.0,
            step=500.0,
            format="euro",
        )

        st.info(AIDE["epargne_disponible"], icon=":material/info:")

    return {
        "revenus_nets_mensuels": revenus_nets_mensuels,
        "credits_en_cours": credits_en_cours,
        "charges_courantes": charges_courantes,
        "loyer_actuel": loyer_actuel,
        "epargne_disponible": epargne_disponible,
    }
