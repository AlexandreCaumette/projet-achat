"""
Trois graphiques suffisent pour la V1, et chacun répond à une vraie question :

Répartition annuelle du remboursement : st.bar_chart(annuel, x="annee", y=["capital_amorti", "interets", "assurance"]). Les barres sont empilées par défaut. On y voit la part des intérêts diminuer au fil du temps, ce qui est la meilleure illustration d'un amortissement.
Capital restant dû : st.line_chart(df, x="mois", y="crd").
Cumul des intérêts et de l'assurance (optionnel) : une colonne cumsum en polars (pl.col("interets").cum_sum()), pour voir ce que coûte vraiment le crédit dans le temps.
"""

import plotly.graph_objects as go
import streamlit as st

from projet_achat.core.resultats import Resultats


def _afficher_graphique_repartition_annuelle(resultats: Resultats) -> None:
    """
    Affiche un graphique de répartition annuelle du remboursement.

    Args:
        resultats (Resultats): Objet contenant les résultats de la simulation.
    """
    df_annuel = resultats.tableau_amortissement_annuel

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=df_annuel["annee"], y=df_annuel["capital_amorti"], name="Capital amorti"
        )
    )
    fig.add_trace(
        go.Bar(x=df_annuel["annee"], y=df_annuel["interets"], name="Intérêts")
    )
    fig.add_trace(
        go.Bar(x=df_annuel["annee"], y=df_annuel["assurance"], name="Assurance")
    )

    fig.update_layout(
        barmode="stack",
        title="Répartition annuelle du remboursement",
        xaxis={"title": "Année", "unifiedhovertitle": {"text": "<b>Année %{x}</b>"}},
        yaxis_title="Montant (€)",
        legend_title="Catégorie",
        template="plotly_white",
        hovermode="x unified",
    )

    st.plotly_chart(fig)


def _afficher_graphique_capital_restant_du(resultats: Resultats) -> None:
    """
    Affiche un graphique du capital restant dû.

    Args:
        resultats (Resultats): Objet contenant les résultats de la simulation.
    """
    df_mensuel = resultats.tableau_amortissement

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=df_mensuel["mois"],
            y=df_mensuel["crd"],
            mode="lines",
            name="Capital restant dû",
        )
    )

    fig.update_layout(
        title="Capital restant dû",
        xaxis={"title": "Mois", "unifiedhovertitle": {"text": "<b>Mois %{x}</b>"}},
        yaxis_title="Montant (€)",
        template="plotly_white",
        hovermode="x unified",
    )

    st.plotly_chart(fig)


def afficher_graphiques(resultats: Resultats) -> None:
    """
    Affiche les graphiques de répartition annuelle du remboursement, capital restant dû et cumul des intérêts et de l'assurance.

    Args:
        resultats (Resultats): Objet contenant les résultats de la simulation.
    """
    st.subheader("Graphiques")

    _afficher_graphique_repartition_annuelle(resultats)

    _afficher_graphique_capital_restant_du(resultats)
