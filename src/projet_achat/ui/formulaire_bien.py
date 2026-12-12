import streamlit as st

from projet_achat.ui.aide import AIDE


def main() -> dict[str, float | str]:
    """Prix d'achat (hors frais)
    Neuf ou ancien (impacte les frais de notaire : ~2-3 % dans le neuf, ~7-8 % dans l'ancien)
    Travaux éventuels (montant, financés ou non)
    Frais d'agence (si à la charge de l'acquéreur)
    Mobilier / frais de déménagement (optionnel)
    """

    st.subheader("1. Le bien")

    prix_achat = st.slider(
        "Prix d'achat (hors frais)",
        min_value=0.0,
        max_value=1e6,
        value=250e3,
        step=5000.0,
        format="euro",
        help=AIDE["prix_achat"],
    )

    neuf_ou_ancien = st.radio(
        "Neuf ou ancien",
        options=["Neuf", "Ancien"],
        index=1,
        help=AIDE["neuf_ou_ancien"],
    )

    travaux = st.slider(
        "Travaux éventuels (montant)",
        min_value=0.0,
        max_value=1e5,
        value=0.0,
        step=1e3,
        format="euro",
        help=AIDE["travaux"],
    )

    frais_agence = st.slider(
        "Frais d'agence (si à la charge de l'acquéreur)",
        min_value=0.0,
        max_value=1e5,
        value=0.0,
        step=1000.0,
        format="euro",
        help=AIDE["frais_agence"],
    )

    mobilier_frais_demenagement = st.slider(
        "Mobilier / frais de déménagement (optionnel)",
        min_value=0.0,
        max_value=1e5,
        value=0.0,
        step=1000.0,
        format="euro",
        help=AIDE["mobilier_frais_demenagement"],
    )

    return {
        "prix_achat": prix_achat,
        "neuf_ou_ancien": neuf_ou_ancien.lower(),
        "travaux": travaux,
        "frais_agence": frais_agence,
        "mobilier_frais_demenagement": mobilier_frais_demenagement,
    }
