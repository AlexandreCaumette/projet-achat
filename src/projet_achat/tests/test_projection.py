from dataclasses import replace

import polars as pl
import pytest

from projet_achat.core import capacite, credit, frais
from projet_achat.core.projection import projection_acheteur, projection_locataire


def construire(p):
    """Tableau d'amortissement + projection acheteur pour des paramètres donnés."""
    tableau = credit.tableau_amortissement(
        capital=frais.capital_emprunte(p),
        taux_annuel=p.taux_nominal,
        duree_annees=p.duree_pret,
        taux_assurance=p.taux_assurance,
    )
    return tableau, projection_acheteur(p, tableau)


# --- projection_acheteur : structure ----------------------------------------


@pytest.mark.parametrize("horizon", [1, 10, 20, 30])
def test_nombre_de_lignes(params, horizon):
    # 30 ans > durée du prêt (20 ans) : la projection doit continuer
    p = replace(params, horizon_revente=horizon, duree_pret=20)
    _, df = construire(p)
    assert df.height == horizon * 12


def test_colonnes_attendues(params):
    _, df = construire(params)
    attendues = {
        "mois",
        "annee",
        "valeur_bien",
        "crd",
        "mensualite_totale",
        "charges_possession",
        "flux_acheteur",
        "patrimoine_net_si_vente",
    }
    assert attendues.issubset(set(df.columns))


def test_mois_et_annees(params):
    _, df = construire(params)
    assert df["mois"][0] == 1
    assert df["mois"][-1] == params.horizon_revente * 12
    assert df["annee"][0] == 1
    assert df["annee"][11] == 1
    assert df["annee"][12] == 2
    assert df["annee"][-1] == params.horizon_revente


def test_pas_de_valeurs_nulles(params):
    p = replace(params, horizon_revente=30, duree_pret=20)
    _, df = construire(p)
    assert df.null_count().sum_horizontal()[0] == 0


# --- projection_acheteur : valeur du bien -----------------------------------


def test_valeur_bien_apres_un_an(params):
    p = replace(params, evolution_prix_bien=0.03)
    _, df = construire(p)
    assert df["valeur_bien"][11] == pytest.approx(p.prix_achat * 1.03)


def test_valeur_bien_interpolation_mensuelle(params):
    p = replace(params, evolution_prix_bien=0.03)
    _, df = construire(p)
    assert df["valeur_bien"][5] == pytest.approx(p.prix_achat * 1.03**0.5)


def test_valeur_bien_constante_sans_evolution(params):
    p = replace(params, evolution_prix_bien=0.0)
    _, df = construire(p)
    assert df["valeur_bien"].min() == pytest.approx(p.prix_achat)
    assert df["valeur_bien"].max() == pytest.approx(p.prix_achat)


# --- projection_acheteur : crédit -------------------------------------------


def test_crd_et_mensualite_lus_dans_le_tableau(params):
    tableau, df = construire(params)
    n = min(params.duree_pret, params.horizon_revente) * 12
    assert df["crd"][:n].to_list() == pytest.approx(tableau["crd"][:n].to_list())
    assert df["mensualite_totale"][:n].to_list() == pytest.approx(
        tableau["mensualite_totale"][:n].to_list()
    )


def test_apres_le_pret_mensualite_et_crd_nuls_mais_charges_non(params):
    p = replace(params, duree_pret=10, horizon_revente=15)
    _, df = construire(p)
    apres = df.filter(pl.col("mois") > 10 * 12)
    assert apres.height == 5 * 12
    assert apres["mensualite_totale"].max() == pytest.approx(0)
    assert apres["crd"].max() == pytest.approx(0)
    assert apres["charges_possession"].min() > 0


def test_dernier_mois_du_pret_puis_zero(params):
    p = replace(params, duree_pret=10, horizon_revente=12)
    tableau, df = construire(p)
    assert df["mensualite_totale"][119] == pytest.approx(
        tableau["mensualite_totale"][119]
    )
    assert df["mensualite_totale"][120] == pytest.approx(0)


# --- projection_acheteur : charges de possession ----------------------------


def test_charges_premiere_annee_non_indexees(params):
    _, df = construire(params)
    attendu = capacite.charges_possession_mensuelles(params)
    assert df["charges_possession"][0] == pytest.approx(attendu)
    assert df["charges_possession"][11] == pytest.approx(attendu)


def test_charges_indexees_par_paliers_annuels(params):
    p = replace(params, inflation=0.02)
    _, df = construire(p)
    base = capacite.charges_possession_mensuelles(p)
    assert df["charges_possession"][12] == pytest.approx(base * 1.02)
    assert df["charges_possession"][24] == pytest.approx(base * 1.02**2)


def test_charges_constantes_sans_inflation(params):
    p = replace(params, inflation=0.0)
    _, df = construire(p)
    assert df["charges_possession"].min() == pytest.approx(
        df["charges_possession"].max()
    )


# --- projection_acheteur : flux et patrimoine -------------------------------


def test_flux_acheteur_egal_mensualite_plus_charges(params):
    _, df = construire(params)
    ecart = (
        (df["flux_acheteur"] - df["mensualite_totale"] - df["charges_possession"])
        .abs()
        .max()
    )
    assert ecart == pytest.approx(0, abs=1e-6)


def test_patrimoine_net_si_vente(params):
    _, df = construire(params)
    attendu = df["valeur_bien"] * (1 - params.frais_revente) - df["crd"]
    ecart = (df["patrimoine_net_si_vente"] - attendu).abs().max()
    assert ecart == pytest.approx(0, abs=1e-6)


def test_patrimoine_egal_valeur_si_pret_rembourse_et_sans_frais(params):
    p = replace(params, duree_pret=10, horizon_revente=15, frais_revente=0.0)
    _, df = construire(p)
    fin = df.filter(pl.col("mois") > 10 * 12)
    ecart = (fin["patrimoine_net_si_vente"] - fin["valeur_bien"]).abs().max()
    assert ecart == pytest.approx(0, abs=0.01)


def test_les_frais_de_revente_reduisent_le_patrimoine(params):
    _, sans = construire(replace(params, frais_revente=0.0))
    _, avec = construire(replace(params, frais_revente=0.05))
    assert avec["patrimoine_net_si_vente"][-1] < sans["patrimoine_net_si_vente"][-1]


# --- projection_locataire ---------------------------------------------------


def test_locataire_nombre_de_lignes_et_colonnes(params):
    _, acheteur = construire(params)
    df = projection_locataire(params, acheteur)
    assert df.height == acheteur.height
    assert df.columns == ["mois", "annee", "loyer", "ecart", "portefeuille_locataire"]


def test_loyer_indexe_par_paliers_annuels(params):
    p = replace(params, inflation=0.02)
    _, acheteur = construire(p)
    df = projection_locataire(p, acheteur)
    assert df["loyer"][0] == pytest.approx(p.loyer_actuel)
    assert df["loyer"][11] == pytest.approx(p.loyer_actuel)
    assert df["loyer"][12] == pytest.approx(p.loyer_actuel * 1.02)


def test_ecart_egal_flux_moins_loyer(params):
    _, acheteur = construire(params)
    df = projection_locataire(params, acheteur)
    attendu = acheteur["flux_acheteur"] - df["loyer"]
    assert (df["ecart"] - attendu).abs().max() == pytest.approx(0, abs=1e-6)


def test_portefeuille_sans_rendement_ni_inflation(params):
    p = replace(params, rendement_epargne=0.0, inflation=0.0)
    _, acheteur = construire(p)
    df = projection_locataire(p, acheteur)
    assert df["portefeuille_locataire"][-1] == pytest.approx(
        p.apport_personnel + df["ecart"].sum()
    )


def test_portefeuille_avec_ecart_nul_croit_au_rendement(params):
    p = replace(params, inflation=0.0, rendement_epargne=0.03, horizon_revente=10)
    # Acheteur fictif dont le flux est exactement égal au loyer : écart nul
    n = p.horizon_revente * 12
    acheteur = pl.DataFrame(
        {
            "mois": list(range(1, n + 1)),
            "annee": [(m - 1) // 12 + 1 for m in range(1, n + 1)],
            "flux_acheteur": [p.loyer_actuel] * n,
        }
    )
    df = projection_locataire(p, acheteur)
    assert df["portefeuille_locataire"][-1] == pytest.approx(
        p.apport_personnel * 1.03**10
    )


def test_premier_mois_du_portefeuille(params):
    _, acheteur = construire(params)
    df = projection_locataire(params, acheteur)
    r_mensuel = (1 + params.rendement_epargne) ** (1 / 12) - 1
    attendu = params.apport_personnel * (1 + r_mensuel) + df["ecart"][0]
    assert df["portefeuille_locataire"][0] == pytest.approx(attendu)


def test_ecart_negatif_diminue_le_portefeuille(params):
    # Loyer très élevé : le locataire retire de l'argent chaque mois
    p = replace(params, loyer_actuel=10_000, rendement_epargne=0.0, inflation=0.0)
    _, acheteur = construire(p)
    df = projection_locataire(p, acheteur)
    assert (df["ecart"] < 0).all()
    assert df["portefeuille_locataire"][-1] < p.apport_personnel
