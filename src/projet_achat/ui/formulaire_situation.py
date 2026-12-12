import streamlit as st

from projet_achat.ui.aide import AIDE


def main() -> dict[str, float]:
    """3. Situation du ménage

    Revenus nets mensuels (ou annuels)
    Charges et crédits existants
    Loyer actuel (pour comparer avec l'achat)
    Épargne disponible et rendement placement (pour le coût d'opportunité)
    """

    st.subheader("3. Situation du ménage")

    revenus_nets_mensuels = st.slider(
        "Revenus nets mensuels (ou annuels)",
        min_value=0.0,
        max_value=1e4,
        value=3e3,
        step=100.0,
        format="euro",
        help=AIDE["revenus_nets_mensuels"],
    )

    credits_en_cours = st.slider(
        "Crédits en cours",
        min_value=0.0,
        max_value=1e4,
        value=500.0,
        step=50.0,
        format="euro",
        help=AIDE["credits_en_cours"],
    )

    charges_courantes = st.slider(
        "Charges courantes",
        min_value=0.0,
        max_value=1e4,
        value=500.0,
        step=50.0,
        format="euro",
        help=AIDE["charges_courantes"],
    )

    loyer_actuel = st.slider(
        "Loyer actuel (pour comparer avec l'achat)",
        min_value=0.0,
        max_value=5e3,
        value=800.0,
        step=50.0,
        format="euro",
        help=AIDE["loyer_actuel"],
    )

    epargne_disponible = st.slider(
        "Épargne disponible et rendement placement (pour le coût d'opportunité)",
        min_value=0.0,
        max_value=2e5,
        value=60_000.0,
        step=500.0,
        format="euro",
        help=AIDE["epargne_disponible"],
    )

    return {
        "revenus_nets_mensuels": revenus_nets_mensuels,
        "credits_en_cours": credits_en_cours,
        "charges_courantes": charges_courantes,
        "loyer_actuel": loyer_actuel,
        "epargne_disponible": epargne_disponible,
    }
