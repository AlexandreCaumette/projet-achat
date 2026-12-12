import pytest

from projet_achat.core.parametres import Parametres


@pytest.fixture
def params() -> Parametres:
    """Jeu de paramètres de référence (achat dans l'ancien)."""
    return Parametres(
        prix_achat=300_000,
        neuf_ou_ancien="ancien",
        travaux=20_000,
        frais_agence=10_000,
        mobilier_frais_demenagement=5_000,
        apport_personnel=60_000,
        duree_pret=20,
        taux_nominal=0.035,
        taux_assurance=0.0035,
        frais_dossier=1_000,
        frais_garantie=1_500,
        revenus_nets_mensuels=5_000,
        credits_en_cours=300,
        charges_courantes=500,
        loyer_actuel=1_000,
        epargne_disponible=80_000,
        taxe_fonciere_annuelle=1_500,
        charges_copropriete_annuelles=2_400,
        assurance_habitation_annuelle=250,
        entretien_annuel=3_000,
        evolution_prix_bien=0.02,
        inflation=0.02,
        evolution_revenus=0.02,
        horizon_revente=10,
        frais_revente=0.05,
        rendement_epargne=0.03,
    )
