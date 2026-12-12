from dataclasses import replace

import pytest

from projet_achat.core import credit
from projet_achat.core.simulation import simuler


def test_cout_total_operation_complet(params):
    r = simuler(params)
    attendu = (
        params.prix_achat * 1.075  # prix + notaire (ancien)
        + params.travaux
        + params.frais_agence
        + params.mobilier_frais_demenagement
        + params.frais_dossier
        + params.frais_garantie
    )
    assert r.cout_total_operation == pytest.approx(attendu)


def test_capital_emprunte_finance_tous_les_frais(params):
    r = simuler(params)
    assert r.capital_emprunte == pytest.approx(
        r.cout_total_operation - params.apport_personnel
    )
    # Garde-fou : le capital emprunté dépasse prix - apport
    assert r.capital_emprunte > params.prix_achat - params.apport_personnel


def test_tableau_a_la_bonne_taille(params):
    r = simuler(params)
    assert r.tableau_amortissement.height == params.duree_pret * 12


def test_mensualites(params):
    r = simuler(params)
    attendue = credit.mensualite(
        r.capital_emprunte, params.taux_nominal, params.duree_pret
    )
    assurance = r.capital_emprunte * params.taux_assurance / 12
    assert r.mensualite_hors_assurance == pytest.approx(attendue)
    assert r.mensualite_totale == pytest.approx(attendue + assurance)


def test_cout_total_credit(params):
    r = simuler(params)
    attendu = (
        r.tableau_amortissement["mensualite_totale"].sum()
        - r.capital_emprunte
        + params.frais_dossier
        + params.frais_garantie
    )
    assert r.cout_total_credit == pytest.approx(attendu)


def test_charges_possession_mensuelles(params):
    r = simuler(params)
    attendu = (
        params.taxe_fonciere_annuelle
        + params.charges_copropriete_annuelles
        + params.assurance_habitation_annuelle
        + params.entretien_annuel
    ) / 12
    assert r.charges_possession_mensuelles == pytest.approx(attendu)


def test_taux_endettement(params):
    r = simuler(params)
    attendu = (
        r.mensualite_totale + params.credits_en_cours
    ) / params.revenus_nets_mensuels
    assert r.taux_endettement == pytest.approx(attendu)


def test_reste_a_vivre(params):
    r = simuler(params)
    attendu = (
        params.revenus_nets_mensuels
        - r.mensualite_totale
        - params.credits_en_cours
        - r.charges_possession_mensuelles
        - params.charges_courantes
    )
    assert r.reste_a_vivre == pytest.approx(attendu)


def test_parametres_invalides_leve_valueerror(params):
    with pytest.raises(ValueError):
        simuler(replace(params, apport_personnel=10_000_000))


def test_simuler_est_deterministe(params):
    r1, r2 = simuler(params), simuler(params)
    assert r1.mensualite_totale == r2.mensualite_totale
    assert r1.cout_total_credit == r2.cout_total_credit
    assert r1.tableau_amortissement.equals(r2.tableau_amortissement)


import dataclasses

from projet_achat.core import projection


def test_projections_presentes_et_bien_dimensionnees(params):
    r = simuler(params)
    n = params.horizon_revente * 12
    assert r.projection_acheteur.height == n
    assert r.projection_locataire.height == n
    assert r.comparaison.height == n
    assert r.projection_capacite.height == params.horizon_revente


def test_ecart_final_coherent_avec_la_comparaison(params):
    r = simuler(params)
    derniere = r.comparaison.row(-1, named=True)
    assert r.ecart_final == pytest.approx(
        derniere["patrimoine_acheteur"] - derniere["patrimoine_locataire"]
    )


def test_point_mort_coherent(params):
    r = simuler(params)
    assert r.point_mort_mois == projection.point_mort(r.comparaison)


def test_annee_1_de_la_projection_capacite_coherente_avec_le_resultat(params):
    r = simuler(params)
    assert r.projection_capacite["taux_endettement"][0] == pytest.approx(
        r.taux_endettement
    )
    assert r.projection_capacite["reste_a_vivre"][0] == pytest.approx(r.reste_a_vivre)


def test_resultats_immuable(params):
    r = simuler(params)
    with pytest.raises(dataclasses.FrozenInstanceError):
        r.ecart_final = 0.0  # type: ignore


@pytest.mark.parametrize(
    "champ, valeur",
    [("horizon_revente", 0), ("evolution_revenus", -1.0), ("rendement_epargne", 0.5)],
)
def test_nouveaux_parametres_invalides(params, champ, valeur):
    with pytest.raises(ValueError):
        simuler(replace(params, **{champ: valeur}))
