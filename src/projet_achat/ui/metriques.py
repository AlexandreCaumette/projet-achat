import streamlit as st
from babel.numbers import format_currency

from projet_achat.core.parametres import Parametres
from projet_achat.core.resultats import Resultats


def p_neg(valeur: float) -> str:
    return f":red[**{format_currency(valeur, currency='EUR', locale='fr_FR')}**]"


def p_pos(valeur: float) -> str:
    return f":green[**{format_currency(valeur, currency='EUR', locale='fr_FR')}**]"


def afficher_metriques(resultats: Resultats, parametres: Parametres):
    """
    2. Les métriques, en colonnes avec st.columns et st.metric. Une organisation lisible :
    - Ligne 1 (le prêt) : mensualité assurance comprise, capital emprunté, coût total du crédit
    - Ligne 2 (l'opération) : coût total de l'opération, frais de notaire
    - Ligne 3 (ta capacité) : taux d'endettement, reste à vivre, charges de possession mensuelles

    Args:
        metriques (dict): Dictionnaire contenant les métriques à afficher.
    """
    st.subheader("Métriques de la simulation")

    st.caption("Les chiffres clés du projet et leurs explications.")

    with st.expander("Mensualité maximale"):
        st.metric(
            label="Mensualité assurance comprise",
            value=resultats.mensualite_totale,
            border=True,
            format="euro",
            width="content",
            help=f"{format_currency(resultats.mensualite_hors_assurance, currency='EUR', locale='fr_FR')} de mensualité + {format_currency(resultats.mensualite_assurance, currency='EUR', locale='fr_FR')} d'assurance",
        )

        st.text(
            "C'est la mensualité maximale que vous aurez à payer chaque mois. Le qualificatif \"maximale\" indique qu'en fonction d'un potentiel différé sur le remboursement du prêt à taux zéro, la mensualité peut varier."
        )

    with st.expander("Le taux d'endettement"):
        st.metric(
            label="Taux d'endettement",
            value=resultats.taux_endettement,
            border=True,
            format="percent",
            width="content",
        )

        st.markdown(
            f"""C'est le ratio entre la sommes de vos mensualités et votre revenu actuel, il ne doit pas dépasser 35%. Il est calculé à partir
            d'une mensualité de {p_neg(resultats.mensualite_totale)} pour ce projet plus la mensualité de vos autres crédits {p_neg(parametres.credits_en_cours)},
            et d'un revenu mensuel de {p_pos(parametres.revenus_nets_mensuels)}."""
        )

    with st.expander("Les charges de possession"):
        st.metric(
            label="Charges de possession mensuelles",
            value=resultats.charges_possession_mensuelles,
            border=True,
            format="euro",
            width="content",
        )

        st.text("Ce sont les charges mensualisées liées à la possession du logement.")

    with st.expander("Le reste à vivre"):
        st.metric(
            label="Reste à vivre",
            value=resultats.reste_a_vivre,
            border=True,
            format="euro",
            width="content",
        )

        st.markdown(
            f"""Une fois déduit de votre revenu ({p_pos(parametres.revenus_nets_mensuels)}) la mensualité ({p_neg(resultats.mensualite_totale)}),
            les charges de possession ({p_neg(resultats.charges_possession_mensuelles)}), et les charges courantes ({p_neg(parametres.charges_courantes)}),
            c'est ce qu'il vous reste pour épargner ou consommer."""
        )

    with st.expander("Le coût total de l'opération d'achat"):
        st.metric(
            label="Coût total de l'opération",
            value=resultats.cout_total_operation,
            border=True,
            format="euro",
            width="content",
        )

        st.markdown(
            f"""C'est l'ensemble des dépenses à engager dès l'achat du bien, hors financement. Il inclue le prix d'achat ({p_neg(parametres.prix_achat)}),
            les frais de notaire ({p_neg(resultats.frais_notaire)}), les travaux ({p_neg(parametres.travaux)}), les frais d'agence ({p_neg(parametres.frais_agence)}),
            le mobilier et le déménagement ({p_neg(parametres.mobilier_frais_demenagement)}). 
            Il inclue aussi les frais de dossier ({p_neg(parametres.frais_dossier)}) et de garantie ({p_neg(parametres.frais_garantie)}) car ils sont à régler dès l'achat."""
        )

    with st.expander("Le coût total du financement du crédit"):
        st.metric(
            label="Coût total du crédit",
            value=resultats.cout_total_credit,
            border=True,
            format="euro",
            width="content",
        )

        st.markdown(
            f"""C'est le coût du financement du crédit (le coût d'emprunter). Il inclue les intérêts ({p_neg(resultats.cout_total_interets)}),
            l'assurance ({p_neg(resultats.cout_total_assurance)}), les frais de dossier ({p_neg(parametres.frais_dossier)})
            et de garantie ({p_neg(parametres.frais_garantie)})."""
        )

    with st.expander("Le capital emprunté"):
        st.metric(
            label="Capital emprunté",
            value=resultats.capital_emprunte,
            border=True,
            format="euro",
            width="content",
        )

        st.markdown(
            f"""C'est la part du coût total de l'opération ({p_neg(resultats.cout_total_operation)}) qui n'est pas couverte par votre apport ({p_pos(parametres.apport_personnel)}).
            A noter que les frais de dossier ({p_neg(parametres.frais_dossier)}) et de garantie ({p_neg(parametres.frais_garantie)}) qui sont inclus dans le coût
            total de l'opération n'existeraient pas si l'apport couvrait tous les coûts de l'achat."""
        )

    with st.expander("Les frais de notaire"):
        st.metric(
            label="Frais de notaire",
            value=resultats.frais_notaire,
            border=True,
            format="euro",
            width="content",
        )
