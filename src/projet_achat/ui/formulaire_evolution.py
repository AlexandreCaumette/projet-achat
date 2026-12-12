import streamlit as st

from projet_achat.ui.aide import AIDE


def main() -> dict[str, float]:
    """5. Hypothèses d'évolution

    Évolution annuelle du prix du bien
    Inflation (loyers, charges)
    Évolution des revenus
    Horizon de revente (dans N années) et frais de revente
    """

    st.subheader("5. Hypothèses d'évolution")

    evolution_prix_bien = st.slider(
        "Évolution annuelle du prix du bien",
        min_value=-0.3,
        max_value=0.3,
        value=0.02,
        step=0.01,
        format="percent",
        help=AIDE["evolution_prix_bien"],
    )

    inflation = st.slider(
        "Inflation (loyers, charges)",
        min_value=-0.05,
        max_value=0.05,
        value=0.015,
        step=0.001,
        format="percent",
        help=AIDE["inflation"],
    )

    evolution_revenus = st.slider(
        "Évolution des revenus",
        min_value=-0.3,
        max_value=0.3,
        value=0.02,
        step=0.01,
        format="percent",
        help=AIDE["evolution_revenus"],
    )

    horizon_revente = st.slider(
        "Horizon de revente (dans N années)",
        min_value=1,
        max_value=30,
        value=10,
        step=1,
        help=AIDE["horizon_revente"],
    )

    frais_revente = st.slider(
        "Frais de revente (en % du prix de vente)",
        min_value=0.0,
        max_value=0.1,
        value=0.07,
        step=0.001,
        format="percent",
        help=AIDE["frais_revente"],
    )

    rendement_epargne = st.slider(
        "Rendement de l'épargne (en %)",
        min_value=0.0,
        max_value=0.1,
        value=0.02,
        step=0.001,
        format="percent",
        help=AIDE["rendement_epargne"],
    )

    return {
        "evolution_prix_bien": evolution_prix_bien,
        "inflation": inflation,
        "evolution_revenus": evolution_revenus,
        "horizon_revente": horizon_revente,
        "frais_revente": frais_revente,
        "rendement_epargne": rendement_epargne,
    }
