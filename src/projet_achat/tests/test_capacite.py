import pytest

from projet_achat.core.capacite import (
    reste_a_vivre,
    taux_endettement,
)


def test_taux_endettement():
    # Cas de test 1 : Mensualité totale 1 500 €, revenus 5 000 €, crédits en cours 300 € : taux d'endettement = 0,36.
    mensualite_totale = 1500
    revenus_mensuels = 5000
    credits_en_cours = 300
    assert taux_endettement(
        mensualite_totale, revenus_mensuels, credits_en_cours
    ) == pytest.approx(0.36)


def test_reste_a_vivre():
    # Cas de test 1 : Mensualité totale 1 500 €, revenus 5 000 €, crédits en cours 300 €, charges de possession 595,83 € : reste à vivre ≈ 2 604,17 €.
    mensualite_totale = 1500
    revenus_mensuels = 5000
    credits_en_cours = 300
    charges_possession = 595.83
    charges_courantes = 500.0

    assert reste_a_vivre(
        mensualite_totale,
        revenus_mensuels,
        credits_en_cours,
        charges_possession,
        charges_courantes,
    ) == pytest.approx(2104.17)
