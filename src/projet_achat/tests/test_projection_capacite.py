from dataclasses import replace

import pytest

from projet_achat.core import capacite
from projet_achat.core.projection import projection_capacite
from projet_achat.core.simulation import simuler
from projet_achat.tests.test_projection import construire


def projeter(p):
    tableau, acheteur = construire(p)
    return tableau, projection_capacite(p, acheteur)


def test_une_ligne_par_annee(params):
    _, df = projeter(params)
    assert df.height == params.horizon_revente
    assert df["annee"].to_list() == list(range(1, params.horizon_revente + 1))


def test_colonnes_attendues(params):
    _, df = projeter(params)
    assert df.columns == [
        "annee",
        "revenus_mensuels",
        "mensualite_totale",
        "credits_en_cours",
        "charges_possession",
        "charges_courantes",
        "taux_endettement",
        "reste_a_vivre",
    ]


def test_revenus_indexes_par_paliers_annuels(params):
    p = replace(params, evolution_revenus=0.02)
    _, df = projeter(p)
    assert df["revenus_mensuels"][0] == pytest.approx(p.revenus_nets_mensuels)
    assert df["revenus_mensuels"][1] == pytest.approx(p.revenus_nets_mensuels * 1.02)
    assert df["revenus_mensuels"][2] == pytest.approx(p.revenus_nets_mensuels * 1.02**2)


def test_annee_1_coherente_avec_simuler(params):
    _, df = projeter(params)
    r = simuler(params)
    assert df["taux_endettement"][0] == pytest.approx(r.taux_endettement)
    assert df["reste_a_vivre"][0] == pytest.approx(r.reste_a_vivre)


def test_annee_1_formule_manuelle(params):
    tableau, df = projeter(params)
    mensualite = tableau["mensualite_totale"][0]
    attendu = (mensualite + params.credits_en_cours) / params.revenus_nets_mensuels
    assert df["taux_endettement"][0] == pytest.approx(attendu)


def test_taux_decroit_quand_les_revenus_augmentent(params):
    p = replace(params, evolution_revenus=0.03, duree_pret=25, horizon_revente=10)
    _, df = projeter(p)
    diffs = df["taux_endettement"].diff().drop_nulls()
    assert (diffs < 0).all()


def test_taux_constant_sans_evolution_des_revenus(params):
    p = replace(params, evolution_revenus=0.0, duree_pret=25, horizon_revente=10)
    _, df = projeter(p)
    assert df["taux_endettement"].min() == pytest.approx(df["taux_endettement"].max())


def test_apres_la_fin_du_pret(params):
    p = replace(params, duree_pret=10, horizon_revente=15, evolution_revenus=0.0)
    _, df = projeter(p)
    apres = df.filter(df["annee"] > 10)
    assert apres.height == 5
    assert apres["mensualite_totale"].max() == pytest.approx(0)
    attendu = p.credits_en_cours / p.revenus_nets_mensuels
    assert apres["taux_endettement"].min() == pytest.approx(attendu)
    assert apres["taux_endettement"].max() == pytest.approx(attendu)


def test_credits_en_cours_constants(params):
    _, df = projeter(params)
    assert df["credits_en_cours"].min() == pytest.approx(params.credits_en_cours)
    assert df["credits_en_cours"].max() == pytest.approx(params.credits_en_cours)


def test_charges_indexees_sur_l_inflation(params):
    p = replace(params, inflation=0.02)
    _, df = projeter(p)
    base = capacite.charges_possession_mensuelles(p)
    assert df["charges_possession"][0] == pytest.approx(base)
    assert df["charges_possession"][1] == pytest.approx(base * 1.02)


def test_reste_a_vivre_formule_coherente(params):
    _, df = projeter(params)
    attendu = (
        df["revenus_mensuels"]
        - df["mensualite_totale"]
        - df["credits_en_cours"]
        - df["charges_possession"]
        - df["charges_courantes"]
    )
    assert (df["reste_a_vivre"] - attendu).abs().max() == pytest.approx(0, abs=1e-6)


def test_reste_a_vivre_augmente_apres_le_pret(params):
    p = replace(
        params, duree_pret=10, horizon_revente=12, evolution_revenus=0.0, inflation=0.0
    )
    _, df = projeter(p)
    assert df["reste_a_vivre"][10] > df["reste_a_vivre"][9]
