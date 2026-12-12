import datetime as dt
import io

import streamlit as st
from xlsxwriter import Workbook

from projet_achat.core.resultats import Resultats


def afficher_tableau_amortissement(resultats: Resultats):
    """
    Affiche le tableau d'amortissement dans l'interface Streamlit.

    Args:
        resultats (ResultatsSimulation): Objet contenant les résultats de la simulation.
    """
    st.subheader("Tableau d'amortissement")

    st.caption("Le détail mensuel ou annuel du remboursement de votre crédit.")

    pas_de_temps = st.segmented_control(
        label="Pas de temps d'affichage",
        options=["Annuel", "Mensuel"],
        default="Annuel",
    )

    column_config = {
        "annee": st.column_config.NumberColumn("Année"),
        "mois": st.column_config.NumberColumn("Mois"),
        "mensualite": st.column_config.NumberColumn(
            "Mensualité",
            format="euro",
            help="La part intérêts + principal de la mensualité",
        ),
        "mensualite_totale": st.column_config.NumberColumn(
            "Mensualité totale",
            format="euro",
            help="La part intérêts + principal + assurance de la mensualité",
        ),
        "interets": st.column_config.NumberColumn("Intérêts", format="euro"),
        "assurance": st.column_config.NumberColumn("Assurance", format="euro"),
        "crd": st.column_config.NumberColumn(
            "Capital restant dû",
            format="euro",
            help="Ce qu'il reste à payer pour solder le crédit",
        ),
        "capital_amorti": st.column_config.NumberColumn(
            "Principal remboursé",
            format="euro",
            help="La part du principal remboursé par cette mensualité",
        ),
    }

    if pas_de_temps == "Annuel":
        df = resultats.tableau_amortissement_annuel

        st.dataframe(
            data=df,
            column_config={
                cle: valeur
                for cle, valeur in column_config.items()
                if cle in df.columns
            },
        )

    else:
        df = resultats.tableau_amortissement

        st.dataframe(
            data=df,
            column_config={
                cle: valeur
                for cle, valeur in column_config.items()
                if cle in df.columns
            },
        )

    with io.BytesIO() as buffer:
        with Workbook(buffer) as workbook:
            df.write_excel(workbook, autofilter=True, autofit=True)

        data = buffer.getvalue()

    st.download_button(
        label="Télécharger le détail",
        icon=":material/download:",
        file_name=f"{dt.datetime.now().strftime('%Y-%m-%dT%H-%M-%S')}_projet_achat_amortissement.xlsx",
        data=data,
        type="primary",
    )
