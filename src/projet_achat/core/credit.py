import polars as pl
from loguru import logger

SCHEMA_TABLEAU = {
    "mois": pl.Int64,
    "mensualite": pl.Float64,
    "interets": pl.Float64,
    "capital_amorti": pl.Float64,
    "assurance": pl.Float64,
    "mensualite_totale": pl.Float64,
    "crd": pl.Float64,
}


def mensualite(capital: float, taux_annuel: float, duree_annees: int) -> float:
    """
    Calcule la mensualité d'un prêt immobilier.

    Args:
        capital (float): Le montant du prêt.
        taux_annuel (float): Le taux d'intérêt annuel en décimal.
        duree_annees (int): La durée du prêt en années.

    Returns:
        float: La mensualité à rembourser.
    """
    taux_mensuel = taux_annuel / 12
    nombre_mensualites = duree_annees * 12

    if taux_mensuel == 0:
        return capital / nombre_mensualites

    mensualite = (
        capital * taux_mensuel / (1 - (1 + taux_mensuel) ** -nombre_mensualites)
    )
    return mensualite


def tableau_amortissement(
    capital,
    taux_annuel,
    duree_annees,
    taux_assurance=0.0,
    assurance_sur_capital_initial=True,
) -> pl.DataFrame:
    """
    Calcule le tableau d'amortissement d'un prêt immobilier.

    Args:
        capital (float): Le montant du prêt.
        taux_annuel (float): Le taux d'intérêt annuel en décimal.
        duree_annees (int): La durée du prêt en années.
        taux_assurance (float, optional): Le taux d'assurance annuel en décimal. Defaults to 0.0.
        assurance_sur_capital_initial (bool, optional): Si True, l'assurance est calculée sur le capital initial. Defaults to True.

    Returns:
        pl.DataFrame: Un DataFrame contenant le tableau d'amortissement.
    """
    logger.info("Calcul du tableau d'amortissement...")

    mensualite_principal = mensualite(capital, taux_annuel, duree_annees)
    nombre_mensualites = int(duree_annees * 12)

    assurance_fixe = capital * taux_assurance / 12

    data = []
    capital_restant = capital

    for mois in range(1, nombre_mensualites + 1):
        if assurance_sur_capital_initial:
            mensualite_assurance = assurance_fixe
        else:
            mensualite_assurance = capital_restant * taux_assurance / 12

        interet = capital_restant * (taux_annuel / 12)
        principal = mensualite_principal - interet
        capital_restant -= principal

        data.append(
            {
                "mois": mois,
                "mensualite": mensualite_principal,
                "mensualite_totale": mensualite_principal + mensualite_assurance,
                "interets": interet,
                "capital_amorti": principal,
                "assurance": mensualite_assurance,
                "crd": max(capital_restant, 0),
            }
        )

    logger.info("Tableau d'amortissement calculé avec succès.")

    return pl.DataFrame(data)


def tableau_ptz(
    montant: float,
    duree_annees: int,
    differe_annees: int,
    taux_assurance: float = 0.0,
) -> pl.DataFrame:
    """
    Calcule le tableau d'amortissement d'un prêt à taux zéro.

    Le PTZ ne porte pas d'intérêts. Pendant le différé, aucun capital n'est
    remboursé ; ensuite le remboursement est linéaire. L'assurance éventuelle
    est calculée sur le capital initial (comme tableau_amortissement avec
    assurance_sur_capital_initial=True) et court sur toute la durée du prêt.

    Args:
        montant (float): Le montant du PTZ. Si 0, un tableau vide est renvoyé.
        duree_annees (int): La durée totale, différé inclus.
        differe_annees (int): La durée du différé.
        taux_assurance (float, optional): Le taux d'assurance annuel en décimal
            (passer 0 si le PTZ n'est pas assuré). Defaults to 0.0.

    Returns:
        pl.DataFrame: Un tableau aux colonnes de SCHEMA_TABLEAU, de
            duree_annees * 12 lignes (vide si montant == 0).

    Raises:
        ValueError: Si le montant est négatif ou si la durée est incohérente.
    """
    if montant < 0:
        raise ValueError("Le montant du PTZ ne peut pas être négatif.")
    if montant == 0:
        return pl.DataFrame(schema=SCHEMA_TABLEAU)
    if differe_annees < 0 or duree_annees <= differe_annees:
        raise ValueError("La durée du PTZ doit être supérieure à son différé.")

    nombre_mensualites = duree_annees * 12
    nombre_mois_differe = differe_annees * 12
    remboursement = montant / (nombre_mensualites - nombre_mois_differe)
    assurance = montant * taux_assurance / 12

    lignes = []
    capital_restant = montant

    for mois in range(1, nombre_mensualites + 1):
        if mois > nombre_mois_differe:
            capital_amorti = remboursement
            capital_restant = max(capital_restant - capital_amorti, 0.0)
        else:
            capital_amorti = 0.0

        lignes.append(
            {
                "mois": mois,
                "mensualite": capital_amorti,
                "interets": 0.0,
                "capital_amorti": capital_amorti,
                "assurance": assurance,
                "mensualite_totale": capital_amorti + assurance,
                "crd": capital_restant,
            }
        )

    return pl.DataFrame(lignes, schema=SCHEMA_TABLEAU)


def cout_total_credit(
    df: pl.DataFrame, frais_dossier: float = 0.0, frais_garantie: float = 0.0
) -> float:
    """
    Calcule le coût total du crédit immobilier.

    Args:
        df (pl.DataFrame): Le DataFrame contenant le tableau d'amortissement.
        frais_dossier (float, optional): Les frais de dossier. Defaults to 0.0.
        frais_garantie (float, optional): Les frais de garantie. Defaults to 0.0.

    Returns:
        float: Le coût total du crédit.
    """
    somme_interets = float(df["interets"].sum())
    somme_assurance = float(df["assurance"].sum())

    return somme_interets + somme_assurance + frais_dossier + frais_garantie


def fusionner_tableaux(principal: pl.DataFrame, ptz: pl.DataFrame) -> pl.DataFrame:
    """
    Fusionne le tableau du prêt principal et celui du PTZ en un seul tableau.

    Le tableau obtenu couvre la durée du plus long des deux prêts. Un prêt
    terminé n'a plus de ligne, donc il ne contribue plus (0) aux sommes.

    Args:
        principal (pl.DataFrame): Le tableau d'amortissement du prêt principal.
        ptz (pl.DataFrame): Le tableau du PTZ (éventuellement vide).

    Returns:
        pl.DataFrame: Un tableau aux colonnes de SCHEMA_TABLEAU, trié par mois.
    """
    colonnes = list(SCHEMA_TABLEAU)
    return (
        pl.concat(
            [principal.select(colonnes), ptz.select(colonnes)],
            how="vertical_relaxed",
        )
        .group_by("mois")
        .agg(pl.exclude("mois").sum())
        .sort("mois")
    )
