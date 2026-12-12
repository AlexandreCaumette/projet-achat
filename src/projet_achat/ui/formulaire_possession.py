import streamlit as st

from projet_achat.ui.aide import AIDE


def main() -> dict[str, float]:
    """4. Coûts de possession

    Taxe foncière
    Charges de copropriété
    Assurance habitation / PNO
    Entretien annuel (règle courante : ~1 % de la valeur du bien)
    Éventuellement chauffage/énergie si tu compares à ta situation actuelle
    """

    st.subheader("4. Coûts de possession")

    taxe_fonciere_annuelle = st.slider(
        "Taxe foncière",
        min_value=0.0,
        max_value=1e4,
        value=1000.0,
        step=50.0,
        format="euro",
        help=AIDE["taxe_fonciere_annuelle"],
    )

    charges_copropriete_annuelles = st.slider(
        "Charges de copropriété",
        min_value=0.0,
        max_value=1e4,
        value=100.0,
        step=50.0,
        format="euro",
        help=AIDE["charges_copropriete_annuelles"],
    )

    assurance_habitation_annuelle = st.slider(
        "Assurance habitation / PNO",
        min_value=0.0,
        max_value=1e3,
        value=300.0,
        step=10.0,
        format="euro",
        help=AIDE["assurance_habitation_annuelle"],
    )

    entretien_annuel = st.slider(
        "Entretien annuel (règle courante : ~1 % de la valeur du bien)",
        min_value=0.0,
        max_value=1e4,
        value=2500.0,
        step=50.0,
        format="euro",
        help=AIDE["entretien_annuel"],
    )

    return {
        "taxe_fonciere_annuelle": taxe_fonciere_annuelle,
        "charges_copropriete_annuelles": charges_copropriete_annuelles,
        "assurance_habitation_annuelle": assurance_habitation_annuelle,
        "entretien_annuel": entretien_annuel,
    }
