import pytest

from projet_achat.core.credit import mensualite, tableau_amortissement

CAPITAL = 200_000.0
TAUX = 0.035
DUREE = 20

# --- mensualite() -----------------------------------------------------------


def test_mensualite_taux_nul():
    assert mensualite(120_000, 0.0, 10) == pytest.approx(1000)


def test_mensualite_valeur_de_reference():
    assert mensualite(CAPITAL, TAUX, DUREE) == pytest.approx(1160, abs=1)


# --- tableau_amortissement() : structure ------------------------------------


def test_nombre_de_lignes():
    df = tableau_amortissement(CAPITAL, TAUX, DUREE)
    assert df.height == DUREE * 12


def test_colonnes_attendues():
    df = tableau_amortissement(CAPITAL, TAUX, DUREE)
    attendues = {"mois", "mensualite", "interets", "capital_amorti", "assurance", "crd"}
    assert attendues.issubset(set(df.columns))


def test_mois_de_1_a_n():
    df = tableau_amortissement(CAPITAL, TAUX, DUREE)
    assert df["mois"][0] == 1
    assert df["mois"][-1] == DUREE * 12


# --- tableau_amortissement() : cohérence financière -------------------------


def test_interets_premier_mois():
    df = tableau_amortissement(CAPITAL, TAUX, DUREE)
    assert df["interets"][0] == pytest.approx(CAPITAL * TAUX / 12)


def test_mensualite_constante_et_egale_a_la_formule():
    df = tableau_amortissement(CAPITAL, TAUX, DUREE)
    attendue = mensualite(CAPITAL, TAUX, DUREE)
    assert df["mensualite"].min() == pytest.approx(attendue)
    assert df["mensualite"].max() == pytest.approx(attendue)


def test_somme_capital_amorti_egale_capital_emprunte():
    df = tableau_amortissement(CAPITAL, TAUX, DUREE)
    assert df["capital_amorti"].sum() == pytest.approx(CAPITAL)


def test_crd_final_nul():
    df = tableau_amortissement(CAPITAL, TAUX, DUREE)
    assert df["crd"][-1] == pytest.approx(0, abs=0.01)


def test_crd_strictement_decroissant():
    df = tableau_amortissement(CAPITAL, TAUX, DUREE)
    diffs = df["crd"].diff().drop_nulls()
    assert (diffs < 0).all()


def test_mensualite_egale_interets_plus_capital_amorti():
    df = tableau_amortissement(CAPITAL, TAUX, DUREE)
    ecart = (df["mensualite"] - df["interets"] - df["capital_amorti"]).abs().max()
    assert ecart == pytest.approx(0, abs=1e-6)


def test_cout_total_des_interets():
    df = tableau_amortissement(CAPITAL, TAUX, DUREE)
    total_rembourse = float(df["mensualite"].sum())
    assert df["interets"].sum() == pytest.approx(total_rembourse - CAPITAL)


def test_taux_nul_pas_d_interets():
    df = tableau_amortissement(120_000, 0.0, 10)
    assert df["interets"].sum() == pytest.approx(0)
    assert df["crd"][-1] == pytest.approx(0, abs=0.01)


# --- tableau_amortissement() : assurance ------------------------------------


def test_assurance_nulle_par_defaut():
    df = tableau_amortissement(CAPITAL, TAUX, DUREE)
    assert df["assurance"].sum() == pytest.approx(0)


def test_assurance_sur_capital_initial_constante():
    taux_assurance = 0.0035
    df = tableau_amortissement(
        CAPITAL,
        TAUX,
        DUREE,
        taux_assurance=taux_assurance,
        assurance_sur_capital_initial=True,
    )
    attendue = CAPITAL * taux_assurance / 12
    assert df["assurance"].min() == pytest.approx(attendue)
    assert df["assurance"].max() == pytest.approx(attendue)


def test_assurance_sur_capital_restant_du_degressive():
    taux_assurance = 0.0035

    df = tableau_amortissement(
        CAPITAL,
        TAUX,
        DUREE,
        taux_assurance=taux_assurance,
        assurance_sur_capital_initial=False,
    )

    # Premier mois : le CRD de début de mois est le capital initial
    assert df["assurance"][0] == pytest.approx(CAPITAL * taux_assurance / 12)

    # Ensuite elle diminue avec le capital restant dû
    assert df["assurance"][-1] < df["assurance"][0]
    assert (df["assurance"].diff().drop_nulls() < 0).all()


def test_assurance_capital_restant_du_moins_chere_que_capital_initial():
    kwargs = {"taux_assurance": 0.0035}

    initial = tableau_amortissement(
        CAPITAL, TAUX, DUREE, assurance_sur_capital_initial=True, **kwargs
    )
    restant = tableau_amortissement(
        CAPITAL, TAUX, DUREE, assurance_sur_capital_initial=False, **kwargs
    )
    assert restant["assurance"].sum() < initial["assurance"].sum()


def test_mensualite_totale_inclut_assurance():
    df = tableau_amortissement(CAPITAL, TAUX, DUREE, taux_assurance=0.0035)
    ecart = (df["mensualite_totale"] - df["mensualite"] - df["assurance"]).abs().max()
    assert ecart == pytest.approx(0, abs=1e-6)
    # mensualité hors assurance = intérêts + capital amorti, même avec assurance
    ecart2 = (df["mensualite"] - df["interets"] - df["capital_amorti"]).abs().max()
    assert ecart2 == pytest.approx(0, abs=1e-6)
