from dataclasses import replace

import pytest

from projet_achat.core.frais import (
    capital_emprunte,
    cout_total_operation,
    frais_notaire,
)


def test_cout_total_reference_ancien(params):
    # 300 000 + 22 500 (notaire 7,5 %) + 20 000 + 10 000 + 5 000 + 1 000 + 1 500
    assert cout_total_operation(params) == pytest.approx(360_000)


def test_cout_total_reference_neuf(params):
    p = replace(params, neuf_ou_ancien="neuf")
    # 300 000 + 7 500 (notaire 2,5 %) + 20 000 + 10 000 + 5 000 + 1 000 + 1 500
    assert cout_total_operation(p) == pytest.approx(345_000)


def test_cout_total_sans_frais_annexes(params):
    p = replace(
        params,
        travaux=0,
        frais_agence=0,
        mobilier_frais_demenagement=0,
        frais_dossier=0,
        frais_garantie=0,
    )
    attendu = p.prix_achat + frais_notaire(p.prix_achat, p.neuf_ou_ancien)
    assert cout_total_operation(p) == pytest.approx(attendu)


@pytest.mark.parametrize(
    "champ",
    ["travaux", "frais_agence", "mobilier_frais_demenagement", "frais_dossier"],
)
def test_chaque_poste_est_compte_une_fois_sans_notaire(params, champ):
    base = cout_total_operation(params)
    p = replace(params, **{champ: getattr(params, champ) + 1_000})
    assert cout_total_operation(p) - base == pytest.approx(1_000)


def test_notaire_calcule_sur_le_prix_seul(params):
    base = cout_total_operation(params)
    p = replace(params, prix_achat=params.prix_achat + 10_000)
    # +10 000 de prix, +7,5 % de notaire sur ces 10 000
    assert cout_total_operation(p) - base == pytest.approx(10_750)


@pytest.mark.parametrize(
    "champ, valeur",
    [
        ("apport_personnel", 120_000),
        ("duree_pret", 25),
        ("taux_nominal", 0.05),
        ("revenus_nets_mensuels", 9_000),
    ],
)
def test_cout_total_independant_du_financement_et_de_la_situation(
    params, champ, valeur
):
    p = replace(params, **{champ: valeur})
    assert cout_total_operation(p) == pytest.approx(cout_total_operation(params))


def test_type_de_bien_invalide(params):
    with pytest.raises(ValueError):
        cout_total_operation(replace(params, neuf_ou_ancien="viager"))


def test_cout_total_ne_modifie_pas_les_parametres(params):
    copie = replace(params)
    cout_total_operation(params)
    assert params == copie


def test_capital_emprunte(params):
    # coût total - apport
    assert capital_emprunte(params) == pytest.approx(360_000 - 60_000)
