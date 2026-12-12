from dataclasses import replace

import polars as pl
import pytest

from projet_achat.core.projection import (
    comparer,
    point_mort,
    projection_locataire,
)
from projet_achat.tests.test_projection import (
    construire,  # ou copie le helper dans conftest.py
)


def faux_acheteur(patrimoines):
    n = len(patrimoines)
    return pl.DataFrame(
        {
            "mois": list(range(1, n + 1)),
            "annee": [(m - 1) // 12 + 1 for m in range(1, n + 1)],
            "patrimoine_net_si_vente": patrimoines,
        }
    )


def faux_locataire(portefeuilles):
    n = len(portefeuilles)
    return pl.DataFrame(
        {
            "mois": list(range(1, n + 1)),
            "portefeuille_locataire": portefeuilles,
        }
    )


# --- comparer ---------------------------------------------------------------


def test_comparer_colonnes_et_ecart():
    df = comparer(faux_acheteur([10.0, 20.0, 30.0]), faux_locataire([15.0, 18.0, 25.0]))
    assert df.columns == [
        "mois",
        "annee",
        "patrimoine_acheteur",
        "patrimoine_locataire",
        "ecart",
    ]
    assert df["ecart"].to_list() == pytest.approx([-5.0, 2.0, 5.0])


def test_comparer_conserve_les_mois():
    df = comparer(faux_acheteur([1.0] * 24), faux_locataire([1.0] * 24))
    assert df.height == 24
    assert df["mois"][0] == 1
    assert df["annee"][-1] == 2


def test_comparer_refuse_des_longueurs_differentes():
    with pytest.raises(ValueError):
        comparer(faux_acheteur([1.0, 2.0]), faux_locataire([1.0]))


def test_comparer_refuse_des_mois_differents():
    locataire = faux_locataire([1.0, 2.0]).with_columns(pl.col("mois") + 1)
    with pytest.raises(ValueError):
        comparer(faux_acheteur([1.0, 2.0]), locataire)


# --- point_mort -------------------------------------------------------------


def cas(ecarts):
    return pl.DataFrame({"mois": list(range(1, len(ecarts) + 1)), "ecart": ecarts})


def test_point_mort_cas_nominal():
    assert point_mort(cas([-2.0, -1.0, 1.0, 2.0])) == 3


def test_point_mort_jamais_atteint():
    assert point_mort(cas([-3.0, -2.0, -1.0])) is None


def test_point_mort_des_le_premier_mois():
    assert point_mort(cas([1.0, 2.0, 3.0])) == 1


def test_point_mort_ecart_nul_ne_compte_pas():
    assert point_mort(cas([-1.0, 0.0, 1.0])) == 3


def test_point_mort_retourne_le_premier_passage_meme_si_retour_en_negatif():
    assert point_mort(cas([-1.0, 1.0, -1.0, 2.0])) == 2


def test_point_mort_independant_de_l_ordre_des_lignes():
    df = cas([-2.0, -1.0, 1.0, 2.0]).reverse()
    assert point_mort(df) == 3


def test_point_mort_renvoie_un_int():
    assert isinstance(point_mort(cas([-1.0, 1.0])), int)


# --- intégration avec le modèle complet -------------------------------------


def comparaison_pour(p):
    _, acheteur = construire(p)
    locataire = projection_locataire(p, acheteur)
    return comparer(acheteur, locataire)


def test_integration_nombre_de_lignes(params):
    df = comparaison_pour(params)
    assert df.height == params.horizon_revente * 12


def test_integration_achat_desavantage_au_depart(params):
    # Les frais de notaire et de revente sont perdus dès le mois 1
    df = comparaison_pour(params)
    assert df["ecart"][0] < 0


def test_integration_forte_hausse_des_prix_donne_un_point_mort(params):
    p = replace(
        params, evolution_prix_bien=0.15, rendement_epargne=0.0, horizon_revente=15
    )
    assert point_mort(comparaison_pour(p)) is not None


def test_integration_forte_baisse_des_prix_pas_de_point_mort(params):
    p = replace(params, evolution_prix_bien=-0.20, horizon_revente=10)
    assert point_mort(comparaison_pour(p)) is None
