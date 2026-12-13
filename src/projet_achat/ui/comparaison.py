import plotly.graph_objects as go
import polars as pl
import streamlit as st
from babel.numbers import format_currency
from plotly.subplots import make_subplots

from projet_achat.core import config
from projet_achat.core.resultats import Resultats
from projet_achat.ui.inputs import select_pas_de_temps
from projet_achat.ui.utils import p_neg, p_pos


def _afficher_onglet_acheter_vs_louer(resultats: Resultats) -> None:
    """Onglet « Acheter vs louer » :

    Deux métriques : le point mort (format_duree(r.point_mort_mois), ou « Aucun sur N ans » si None) et l'écart de patrimoine à l'horizon (format_euros, avec delta positif ou négatif selon le signe).
    Une phrase de lecture : « À N ans, acheter vous laisse X € de plus (ou de moins) que louer. » Le signe de ecart_final décide du texte.
    Le graphique des deux patrimoines : st.line_chart sur r.comparaison, avec les colonnes renommées en français et l'axe en années (mois / 12) plutôt qu'en mois.
    Un st.caption qui rappelle les hypothèses : taux constants, fiscalité de l'épargne non modélisée, loyer sans charges. Une simulation sans ses hypothèses visibles pousse à lui faire dire plus qu'elle ne peut.
    Une explication courte du début de courbe : l'écart est négatif au départ car les frais de notaire, de garantie et de dossier sont dépensés immédiatement.
    """
    pas_de_temps = select_pas_de_temps.main()

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    df_comparaison = (
        resultats.comparaison.group_by(pas_de_temps)
        .agg(pl.sum("patrimoine_acheteur", "patrimoine_locataire", "ecart"))
        .sort(pas_de_temps)
    )

    fig.add_trace(
        go.Bar(
            x=df_comparaison[pas_de_temps],
            y=df_comparaison["ecart"],
            name="Ecart",
            customdata=[
                format_currency(
                    v,
                    "EUR",
                    locale="fr_FR",
                )
                for v in df_comparaison["ecart"]
            ],
            hovertemplate="%{customdata}<extra></extra>",
        ),
        secondary_y=True,
    )

    fig.add_trace(
        go.Scatter(
            x=df_comparaison[pas_de_temps],
            y=df_comparaison["patrimoine_acheteur"],
            name="Acheteur",
            mode="lines+markers",
            customdata=[
                format_currency(
                    v,
                    "EUR",
                    locale="fr_FR",
                )
                for v in df_comparaison["patrimoine_acheteur"]
            ],
            hovertemplate="%{customdata}<extra></extra>",
        )
    )

    fig.add_trace(
        go.Scatter(
            x=df_comparaison[pas_de_temps],
            y=df_comparaison["patrimoine_locataire"],
            name="Locataire",
            mode="lines+markers",
            customdata=[
                format_currency(
                    v,
                    "EUR",
                    locale="fr_FR",
                )
                for v in df_comparaison["patrimoine_locataire"]
            ],
            hovertemplate="%{customdata}<extra></extra>",
        )
    )

    fig.update_layout(
        hovermode="x unified",
        yaxis={"title": "Patrimoine (en €)", "ticksuffix": " €"},
        xaxis={"title": pas_de_temps},
        yaxis2={"title": "Ecart (en €)", "ticksuffix": " €"},
        title="Comparaison de l'évolution du patrimoine entre un acheter ou louer",
    )

    st.plotly_chart(fig)

    with st.expander("Point mort"):
        st.metric(
            label="Point mort",
            value=resultats.point_mort_mois
            if resultats.point_mort_mois is not None
            else f"Aucun sur {resultats.horizon_simulation} ans",
            border=True,
            width="content",
        )

        st.text("""
        Le point mort désigne le moment où le patrimoine dans le scénario d'achat devient plus élevé que le patrimoine dans le scénario de location.
        Au début de la simulation, le scénario d'achat part d'une dette importante et la rembourse petit à petit, alors que le scénario de location voit son patrimoine financier fructifier.
        Mais au bout d'un certain temps (le point mort), le patrimoine issu de l'achat dépasse celui issu de la location, éventuellement...""")

    with st.expander("Écart de patrimoine à l'horizon"):
        st.metric(
            label="Écart de patrimoine à l'horizon (Acheteur - Locataire)",
            value=format_currency(
                resultats.ecart_final, currency="EUR", locale="fr_FR"
            ),
            help="Positif : acheter est plus rentable que louer. Négatif : louer est plus rentable que acheter.",
            border=True,
            width="content",
        )

        st.markdown(
            f"""À un horizon de {resultats.horizon_simulation} ans, acheter vous laisse {p_neg(resultats.ecart_final) if resultats.ecart_final < 0 else p_pos(resultats.ecart_final)} 
            de {"plus" if resultats.ecart_final > 0 else "moins"} que louer."""
        )

    st.caption(
        "Hypothèses : taux constants, fiscalité de l'épargne non modélisée, loyer sans charges. Une simulation sans ses hypothèses visibles pousse à lui faire dire plus qu'elle ne peut."
    )


def _afficher_onglet_capacite_dans_le_temps(resultats: Resultats) -> None:
    """Onglet « Capacité dans le temps » :

    Courbe du taux d'endettement par année, avec une colonne constante seuil (la constante SEUIL_ENDETTEMENT déjà définie) pour tracer la limite de 35 %. Multiplie par 100 à l'affichage uniquement pour garder ta convention.
    Courbe ou tableau du reste à vivre annuel.
    """
    fig_endettement = go.Figure()

    fig_endettement.add_trace(
        go.Scatter(
            x=resultats.projection_capacite["annee"],
            y=resultats.projection_capacite["taux_endettement"] * 100,
            mode="lines+markers",
            name="Taux d'endettement",
        )
    )

    fig_endettement.add_trace(
        go.Scatter(
            x=resultats.projection_capacite["annee"],
            y=[config.SEUIL_ENDETTEMENT * 100] * len(resultats.projection_capacite),
            mode="lines",
            name="Seuil de 35 %",
        )
    )

    fig_endettement.update_layout(
        title="Taux d'endettement dans le temps",
        xaxis_title="Année",
        yaxis_title="Taux d'endettement (%)",
        legend_title="Légende",
    )

    st.plotly_chart(fig_endettement)

    fig_reste_a_vivre = go.Figure()

    fig_reste_a_vivre.add_trace(
        go.Scatter(
            x=resultats.projection_capacite["annee"],
            y=resultats.projection_capacite["reste_a_vivre"],
            mode="lines+markers",
            name="Reste à vivre",
        )
    )

    fig_reste_a_vivre.update_layout(
        title="Reste à vivre dans le temps",
        xaxis_title="Année",
        yaxis_title="Reste à vivre (€)",
        legend_title="Légende",
    )

    st.plotly_chart(fig_reste_a_vivre)


def afficher_comparaison(resultats: Resultats) -> None:
    st.subheader("Comparaison entre l'achat et la location")

    _afficher_onglet_acheter_vs_louer(resultats)

    st.divider()

    _afficher_onglet_capacite_dans_le_temps(resultats)
