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
    with st.expander("Apport personnel", expanded=True):
        apport_personnel = st.slider(
            "Apport personnel",
            min_value=0.0,
            max_value=5e5,
            value=50e3,
            step=5000.0,
            format="euro",
        )

        st.info(AIDE["apport_personnel"], icon=":material/info:")

    with st.expander("Durée du prêt", expanded=True):
        duree_pret = st.slider(
            "Durée du prêt (en années)",
            min_value=1,
            max_value=25,
            value=20,
            step=1,
        )

        st.info(AIDE["duree_pret"], icon=":material/info:")

    with st.expander("Taux du crédit", expanded=True):
        taux_nominal = st.slider(
            "Taux nominal du crédit",
            min_value=0.0,
            max_value=0.1,
            value=0.03,
            step=0.001,
            format="percent",
        )

        st.info(AIDE["taux_nominal"], icon=":material/info:")

    with st.expander("Taux de l'assurance", expanded=True):
        taux_assurance = st.slider(
            "Taux de l'assurance emprunteur (en % du capital initial ou du capital restant dû)",
            min_value=0.0,
            max_value=0.01,
            value=0.003,
            step=0.0005,
            format="percent",
        )

        st.info(AIDE["taux_assurance"], icon=":material/info:")

    with st.expander("Frais de dossier", expanded=True):
        frais_dossier = st.slider(
            "Frais de dossier",
            min_value=0.0,
            max_value=5e4,
            value=1000.0,
            step=100.0,
            format="euro",
        )

        st.info(AIDE["frais_dossier"], icon=":material/info:")

    with st.expander("Frais de garantie", expanded=True):
        frais_garantie = st.slider(
            "Frais de garantie (caution, hypothèque)",
            min_value=0.0,
            max_value=1e5,
            value=0.0,
            step=100.0,
            format="euro",
        )

        st.info(AIDE["frais_garantie"], icon=":material/info:")

    with st.expander("Montant du prêt à taux zéro", expanded=True):
        ptz_montant = st.slider(
            "Montant du PTZ",
            min_value=0.0,
            max_value=1e5,
            value=0.0,
            step=1000.0,
            format="euro",
        )

        st.info(AIDE["ptz_montant"], icon=":material/info:")

    with st.expander("Durée du prêt à taux zéro", expanded=True):
        ptz_duree = st.slider(
            "Durée du PTZ (en années)",
            min_value=0,
            max_value=30,
            value=0,
            step=1,
        )

        st.info(AIDE["ptz_duree"], icon=":material/info:")

    with st.expander("Différé du prêt à taux zéro", expanded=True):
        ptz_differe = st.slider(
            "Différé du PTZ (en années)",
            min_value=0,
            max_value=10,
            value=0,
            step=1,
        )

        st.info(AIDE["ptz_differe"], icon=":material/info:")

    with st.expander("Assurance sur le prêt à taux zéro", expanded=True):
        ptz_avec_assurance = st.checkbox(
            "Assurance du PTZ (optionnel)",
            value=False,
        )

        st.info(AIDE["ptz_avec_assurance"], icon=":material/info:")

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
