from projet_achat.core.parametres import Parametres


def charges_possession_mensuelles(p: Parametres) -> float:
    """
    Calcule les charges de possession mensuelles.

    Args:
        p (Parametres): Les paramètres de l'application.

    Returns:
        float: Les charges de possession mensuelles.
    """
    return (
        p.taxe_fonciere_annuelle
        + p.charges_copropriete_annuelles
        + p.assurance_habitation_annuelle
        + p.entretien_annuel
    ) / 12


def taux_endettement(
    mensualite_totale: float, revenus_mensuels: float, credits_en_cours: float
) -> float:
    """
    Calcule le taux d'endettement.

    Args:
        mensualite_totale (float): La mensualité totale du prêt.
        revenus_mensuels (float): Les revenus mensuels.
        credits_en_cours (float): Les crédits en cours.

    Returns:
        float: Le taux d'endettement.

    Raises:
        ValueError: Si les revenus sont inférieurs ou égaux à zéro.
    """
    if revenus_mensuels <= 0:
        raise ValueError("Les revenus doivent être supérieurs à zéro.")

    return (mensualite_totale + credits_en_cours) / revenus_mensuels


def reste_a_vivre(
    mensualite_totale: float,
    revenus_mensuels: float,
    credits_en_cours: float,
    charges_possession: float,
    charges_courantes: float,
) -> float:
    """
    Calcule le reste à vivre.

    Args:
        mensualite_totale (float): La mensualité totale du prêt.
        revenus_mensuels (float): Les revenus mensuels.
        credits_en_cours (float): Les crédits en cours.
        charges_possession (float): Les charges de possession.
        charges_courantes (float): Les charges courantes.

    Returns:
        float: Le reste à vivre.
    """
    return (
        revenus_mensuels
        - mensualite_totale
        - credits_en_cours
        - charges_possession
        - charges_courantes
    )
