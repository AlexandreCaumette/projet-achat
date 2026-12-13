import streamlit as st


def main() -> str:
    options_pas_de_temps = {"Annuel": "annee", "Mensuel": "mois"}

    pas_de_temps = st.segmented_control(
        label="Pas de temps d'affichage",
        options=options_pas_de_temps,
        default=next(iter(options_pas_de_temps.keys())),
        key="select_pas_de_temps",
    )

    if pas_de_temps is None:
        pas_de_temps = "Annuel"

    return options_pas_de_temps.get(pas_de_temps, "annee")
