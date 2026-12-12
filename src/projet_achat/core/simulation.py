import streamlit as st

from projet_achat.core import capacite, credit, frais, projection
from projet_achat.core.parametres import Parametres
from projet_achat.core.resultats import Resultats


@st.cache_data(show_spinner=False)
def simuler(p: Parametres) -> Resultats:
    """
    Simule l'achat d'un bien immobilier en fonction des paramètres fournis.

    Args:
        p (Parametres): Les paramètres de l'application.

    Returns:
        Resultats: Les résultats de la simulation.
    """
    # Valider les paramètres
    p.valider()

    # Calculer les frais de notaire et le coût total de l'opération
    frais_notaire = frais.frais_notaire(p.prix_achat, p.neuf_ou_ancien)
    cout_total_operation = frais.cout_total_operation(p)

    # Calculer le capital emprunté
    capital_total = frais.capital_emprunte(p)

    capital_principal = capital_total - p.ptz_montant

    tableau_principal = credit.tableau_amortissement(
        capital=capital_principal,
        taux_annuel=p.taux_nominal,
        duree_annees=p.duree_pret,
        taux_assurance=p.taux_assurance,
    )
    tableau_ptz = credit.tableau_ptz(
        p.ptz_montant,
        p.ptz_duree,
        p.ptz_differe,
        taux_assurance=p.taux_assurance if p.ptz_avec_assurance else 0.0,
    )

    tableau = credit.fusionner_tableaux(tableau_principal, tableau_ptz)

    # Obtenir la mensualité totale (la plus élevée si l'assurance est dégressive)
    mensualite_totale = tableau["mensualite_totale"].max()
    mensualite_assurance = tableau["assurance"].max()

    # Convertir en float pour éviter les problèmes de type
    mensualite_assurance = float(mensualite_assurance)  # type: ignore
    mensualite_totale = float(mensualite_totale)  # type: ignore

    mensualite_hors_assurance = float(tableau["mensualite"][0])

    # Calculer le coût total du crédit (dossier et garantie inclus)
    cout_total_interets = float(tableau["interets"].sum())
    cout_total_assurance = float(tableau["assurance"].sum())

    cout_total_credit = credit.cout_total_credit(
        p.frais_dossier,
        p.frais_garantie,
        cout_total_interets=cout_total_interets,
        cout_total_assurance=cout_total_assurance,
    )

    # Calculer les charges de possession mensuelles
    charges_possession = capacite.charges_possession_mensuelles(p)

    # Calculer le taux d'endettement
    taux_endettement_value = capacite.taux_endettement(
        mensualite_totale, p.revenus_nets_mensuels, p.credits_en_cours
    )

    # Calculer le reste à vivre
    reste_a_vivre_value = capacite.reste_a_vivre(
        mensualite_totale,
        p.revenus_nets_mensuels,
        p.credits_en_cours,
        charges_possession,
        p.charges_courantes,
    )

    acheteur = projection.projection_acheteur(p, tableau)
    locataire = projection.projection_locataire(p, acheteur)
    comparaison = projection.comparer(acheteur, locataire)
    capacite_projetee = projection.projection_capacite(p, acheteur)

    # Construire et retourner les résultats
    return Resultats(
        frais_notaire=frais_notaire,
        cout_total_operation=cout_total_operation,
        capital_emprunte=capital_total,
        cout_total_interets=cout_total_interets,
        cout_total_assurance=cout_total_assurance,
        capital_principal=capital_principal,
        ptz_montant=p.ptz_montant,
        tableau_amortissement=tableau,
        mensualite_totale=mensualite_totale,
        mensualite_hors_assurance=mensualite_hors_assurance,
        mensualite_assurance=mensualite_assurance,
        cout_total_credit=cout_total_credit,
        charges_possession_mensuelles=charges_possession,
        taux_endettement=taux_endettement_value,
        reste_a_vivre=reste_a_vivre_value,
        projection_acheteur=acheteur,
        projection_locataire=locataire,
        comparaison=comparaison,
        projection_capacite=capacite_projetee,
        point_mort_mois=projection.point_mort(comparaison),
        ecart_final=float(comparaison["ecart"][-1]),
    )
