import streamlit as st

from projet_achat.ui.aide import AIDE


def main() -> dict[str, float]:
    """5. Hypothèses d'évolution

    Évolution annuelle du prix du bien
    Inflation (loyers, charges)
    Évolution des revenus
    Horizon de revente (dans N années) et frais de revente
    """

    with st.expander("Évolution annuelle du prix du bien", expanded=True):
        evolution_prix_bien = st.slider(
            "Évolution annuelle du prix du bien",
            min_value=-0.3,
            max_value=0.3,
            value=0.02,
            step=0.01,
            format="percent",
        )

        st.info(AIDE["evolution_prix_bien"], icon=":material/info:")

    with st.expander("Inflation", expanded=True):
        inflation = st.slider(
            "Inflation (loyers, charges)",
            min_value=-0.05,
            max_value=0.05,
            value=0.015,
            step=0.001,
            format="percent",
        )

        st.info(AIDE["inflation"], icon=":material/info:")

    with st.expander("Évolution des revenus", expanded=True):
        evolution_revenus = st.slider(
            "Évolution des revenus",
            min_value=-0.3,
            max_value=0.3,
            value=0.02,
            step=0.01,
            format="percent",
        )

        st.info(AIDE["evolution_revenus"], icon=":material/info:")

    with st.expander("Horizon de revente", expanded=True):
        horizon_revente = st.slider(
            "Horizon de revente (dans N années)",
            min_value=1,
            max_value=30,
            value=10,
            step=1,
        )

        st.info(AIDE["horizon_revente"], icon=":material/info:")

    with st.expander("Frais de revente", expanded=True):
        frais_revente = st.slider(
            "Frais de revente (en % du prix de vente)",
            min_value=0.0,
            max_value=0.1,
            value=0.07,
            step=0.001,
            format="percent",
        )
        st.info(AIDE["frais_revente"], icon=":material/info:")

    with st.expander("Rendement de l'épargne", expanded=True):
        rendement_epargne = st.slider(
            "Rendement de l'épargne (en %)",
            min_value=0.0,
            max_value=0.1,
            value=0.02,
            step=0.001,
            format="percent",
        )

        st.info(AIDE["rendement_epargne"], icon=":material/info:")

    return {
        "evolution_prix_bien": evolution_prix_bien,
        "inflation": inflation,
        "evolution_revenus": evolution_revenus,
        "horizon_revente": horizon_revente,
        "frais_revente": frais_revente,
        "rendement_epargne": rendement_epargne,
    }
