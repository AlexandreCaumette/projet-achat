import streamlit as st

from projet_achat.ui.aide import AIDE


def main() -> dict[str, float]:
    """Apport personnel
    Durée du prêt (en années)
    Taux nominal du crédit
    Taux de l'assurance emprunteur (en % du capital initial ou du capital restant dû)
    Frais de dossier et de garantie (caution, hypothèque)
    Prêts aidés éventuels : PTZ, prêt employeur, prêt à taux zéro (montant, durée, différé)
    Modulation éventuelle : remboursement anticipé, différé
    """

    st.subheader("2. Le financement")

    apport_personnel = st.slider(
        "Apport personnel",
        min_value=0.0,
        max_value=5e5,
        value=50e3,
        step=5000.0,
        format="euro",
        help=AIDE["apport_personnel"],
    )

    duree_pret = st.slider(
        "Durée du prêt (en années)",
        min_value=1,
        max_value=25,
        value=20,
        step=1,
        help=AIDE["duree_pret"],
    )

    taux_nominal = st.slider(
        "Taux nominal du crédit",
        min_value=0.0,
        max_value=0.1,
        value=0.03,
        step=0.001,
        format="percent",
        help=AIDE["taux_nominal"],
    )

    taux_assurance = st.slider(
        "Taux de l'assurance emprunteur (en % du capital initial ou du capital restant dû)",
        min_value=0.0,
        max_value=0.1,
        value=0.036,
        step=0.001,
        format="percent",
        help=AIDE["taux_assurance"],
    )

    frais_dossier = st.slider(
        "Frais de dossier",
        min_value=0.0,
        max_value=5e4,
        value=1000.0,
        step=100.0,
        format="euro",
        help=AIDE["frais_dossier"],
    )

    frais_garantie = st.slider(
        "Frais de garantie (caution, hypothèque)",
        min_value=0.0,
        max_value=1e5,
        value=0.0,
        step=100.0,
        format="euro",
        help=AIDE["frais_garantie"],
    )

    ptz_montant = st.slider(
        "Montant du PTZ",
        min_value=0.0,
        max_value=1e5,
        value=0.0,
        step=1000.0,
        format="euro",
        help=AIDE["ptz_montant"],
    )

    ptz_duree = st.slider(
        "Durée du PTZ (en années)",
        min_value=0,
        max_value=30,
        value=0,
        step=1,
        help=AIDE["ptz_duree"],
    )

    ptz_differe = st.slider(
        "Différé du PTZ (en années)",
        min_value=0,
        max_value=10,
        value=0,
        step=1,
        help=AIDE["ptz_differe"],
    )

    ptz_avec_assurance = st.checkbox(
        "Assurance du PTZ (optionnel)",
        value=False,
        help=AIDE["ptz_avec_assurance"],
    )

    return {
        "apport_personnel": apport_personnel,
        "duree_pret": duree_pret,
        "taux_nominal": taux_nominal,
        "taux_assurance": taux_assurance,
        "frais_dossier": frais_dossier,
        "frais_garantie": frais_garantie,
        "ptz_montant": ptz_montant,
        "ptz_duree": ptz_duree,
        "ptz_differe": ptz_differe,
        "ptz_avec_assurance": ptz_avec_assurance,
    }
