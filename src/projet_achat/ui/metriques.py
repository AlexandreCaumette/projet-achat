import locale

import streamlit as st

from projet_achat.core import config
from projet_achat.core.resultats import Resultats

locale.setlocale(locale.LC_ALL, "fr_FR.UTF-8")


def afficher_metriques(resultats: Resultats):
    """
    2. Les métriques, en colonnes avec st.columns et st.metric. Une organisation lisible :
    - Ligne 1 (le prêt) : mensualité assurance comprise, capital emprunté, coût total du crédit
    - Ligne 2 (l'opération) : coût total de l'opération, frais de notaire
    - Ligne 3 (ta capacité) : taux d'endettement, reste à vivre, charges de possession mensuelles

    Args:
        metriques (dict): Dictionnaire contenant les métriques à afficher.
    """
    st.subheader("Métriques de la simulation")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        label="Mensualité assurance comprise",
        value=resultats.mensualite_totale,
        border=True,
        format="euro",
        help=f"{locale.currency(resultats.mensualite_hors_assurance, grouping=True)} de mensualité + {locale.currency(resultats.mensualite_assurance, grouping=True)} d'assurance",
    )

    col2.metric(
        label="Capital emprunté",
        value=resultats.capital_emprunte,
        border=True,
        format="euro",
    )

    col3.metric(
        label="Coût total du crédit",
        value=resultats.cout_total_credit,
        border=True,
        format="euro",
    )

    col1.metric(
        label="Coût total de l'opération",
        value=resultats.cout_total_operation,
        border=True,
        format="euro",
    )

    col2.metric(
        label="Frais de notaire",
        value=resultats.frais_notaire,
        border=True,
        format="euro",
    )

    col1.metric(
        label="Taux d'endettement",
        value=resultats.taux_endettement,
        border=True,
        format="percent",
    )

    if resultats.taux_endettement > config.SEUIL_ENDETTEMENT:
        col1.warning(
            f"Votre taux d'endettement est supérieur à {config.SEUIL_ENDETTEMENT * 100:.0f}%, le seuil recommandé par le HCFS."
        )

    col2.metric(
        label="Reste à vivre", value=resultats.reste_a_vivre, border=True, format="euro"
    )

    col3.metric(
        label="Charges de possession mensuelles",
        value=resultats.charges_possession_mensuelles,
        border=True,
        format="euro",
    )
