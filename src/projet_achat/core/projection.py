import polars as pl

from projet_achat.core import capacite
from projet_achat.core.parametres import Parametres


def projection_acheteur(p: Parametres, tableau: pl.DataFrame) -> pl.DataFrame:
    """
    Projette les flux financiers de l'acheteur sur la durée de l'horizon de revente.

    Elle renvoie un DataFrame polars de horizon_revente * 12 lignes, avec les colonnes :
        mois, annee
        valeur_bien : prix_achat * (1 + evolution_prix_bien) ** (mois / 12)
        crd : lu dans le tableau d'amortissement pour mois ≤ n, sinon 0
        mensualite_totale : lue dans le tableau pour mois ≤ n, sinon 0
        charges_possession : charges_possession_mensuelles(p) * facteur_annee
        flux_acheteur : mensualite_totale + charges_possession
        patrimoine_net_si_vente : valeur_bien - crd - frais_revente * valeur_bien

    Args:
        p (Parametres): Les paramètres de l'application.
        tableau (pl.DataFrame): Le tableau d'amortissement du prêt.

    Returns:
        pl.DataFrame: Un DataFrame contenant les flux financiers projetés.
    """
    # Créer un DataFrame avec les mois et années
    df = pl.DataFrame({"mois": pl.int_range(1, p.horizon_revente * 12 + 1, eager=True)})

    df = df.with_columns(((pl.col("mois") - 1) // 12 + 1).alias("annee"))

    # Calculer la valeur du bien pour chaque mois
    df = df.with_columns(
        (p.prix_achat * (1 + p.evolution_prix_bien) ** (pl.col("mois") / 12)).alias(
            "valeur_bien"
        )
    )

    # Ajouter le capital restant dû et la mensualité totale depuis le tableau d'amortissement
    df = df.join(
        tableau.select("mois", "crd", "mensualite_totale"), on="mois", how="left"
    )

    df = df.with_columns(pl.col("crd", "mensualite_totale").fill_null(0.0))

    # Ajouter les charges de possession mensuelles
    df = df.with_columns(
        (
            capacite.charges_possession_mensuelles(p)
            * (1 + p.inflation) ** (pl.col("annee") - 1)
        ).alias("charges_possession")
    )

    # Calculer le flux de l'acheteur pour chaque mois
    df = df.with_columns(
        (pl.col("mensualite_totale") + pl.col("charges_possession")).alias(
            "flux_acheteur"
        )
    )

    # Calculer le patrimoine net si vente pour chaque mois
    df = df.with_columns(
        (
            pl.col("valeur_bien")
            - pl.col("crd")
            - (p.frais_revente) * pl.col("valeur_bien")
        ).alias("patrimoine_net_si_vente")
    )

    return df


def projection_locataire(p: Parametres, acheteur: pl.DataFrame) -> pl.DataFrame:
    """
    Projette le patrimoine du locataire sur l'horizon de revente.

    Le locataire place l'apport au départ, puis chaque mois l'écart entre ce que
    paierait l'acheteur (mensualité + charges de possession) et son loyer.
    Si l'écart est négatif (louer coûte plus cher), il est retiré du portefeuille.

    Conventions :
        - le loyer est indexé par paliers annuels : loyer_actuel la première année ;
        - l'écart est placé en fin de mois, après la croissance du mois ;
        - le rendement annuel est converti en rendement mensuel équivalent.

    Args:
        p (Parametres): Les paramètres de l'application.
        acheteur (pl.DataFrame): La projection de l'acheteur
            (colonnes mois, annee, flux_acheteur).

    Returns:
        pl.DataFrame: colonnes mois, annee, loyer, ecart, portefeuille_locataire.
    """
    rendement_mensuel = (1 + p.rendement_epargne) ** (1 / 12) - 1
    portefeuille = p.apport_personnel

    lignes = []
    for mois, annee, flux in zip(
        acheteur["mois"], acheteur["annee"], acheteur["flux_acheteur"]
    ):
        loyer = p.loyer_actuel * (1 + p.inflation) ** (annee - 1)
        ecart = flux - loyer
        portefeuille = portefeuille * (1 + rendement_mensuel) + ecart

        lignes.append(
            {
                "mois": mois,
                "annee": annee,
                "loyer": loyer,
                "ecart": ecart,
                "portefeuille_locataire": portefeuille,
            }
        )

    return pl.DataFrame(
        lignes,
        schema={
            "mois": pl.Int64,
            "annee": pl.Int64,
            "loyer": pl.Float64,
            "ecart": pl.Float64,
            "portefeuille_locataire": pl.Float64,
        },
    )


def comparer(acheteur: pl.DataFrame, locataire: pl.DataFrame) -> pl.DataFrame:
    """
    Compare le patrimoine de l'acheteur et celui du locataire mois par mois.

    Args:
        acheteur (pl.DataFrame): Projection acheteur (mois, annee, patrimoine_net_si_vente).
        locataire (pl.DataFrame): Projection locataire (mois, portefeuille_locataire).

    Returns:
        pl.DataFrame: colonnes mois, annee, patrimoine_acheteur,
            patrimoine_locataire, ecart (acheteur - locataire).

    Raises:
        ValueError: Si les deux projections ne couvrent pas les mêmes mois.
    """
    if acheteur.height != locataire.height or not acheteur["mois"].equals(
        locataire["mois"]
    ):
        raise ValueError("Les projections acheteur et locataire sont incohérentes.")

    return pl.DataFrame(
        {
            "mois": acheteur["mois"],
            "annee": acheteur["annee"],
            "patrimoine_acheteur": acheteur["patrimoine_net_si_vente"],
            "patrimoine_locataire": locataire["portefeuille_locataire"],
        }
    ).with_columns(
        (pl.col("patrimoine_acheteur") - pl.col("patrimoine_locataire")).alias("ecart")
    )


def point_mort(comparaison: pl.DataFrame) -> int | None:
    """
    Renvoie le premier mois où le patrimoine de l'acheteur dépasse celui du locataire.

    Returns:
        int | None: Le numéro du mois, ou None si l'achat ne rattrape jamais
            la location dans l'horizon.
    """
    positifs = comparaison.filter(pl.col("ecart") > 0)

    if positifs.height == 0:
        return None

    return int(positifs["mois"].min())  # type: ignore


def projection_capacite(p: Parametres, acheteur: pl.DataFrame) -> pl.DataFrame:
    """
    Projette année par année le taux d'endettement et le reste à vivre.

    Conventions :
        - revenus indexés par paliers annuels (evolution_revenus) ;
        - mensualité de l'année = mensualité totale la plus élevée de l'année ;
        - crédits en cours constants (hypothèse prudente) ;
        - charges de possession issues de la projection acheteur (indexées
          sur l'inflation).

    Args:
        p (Parametres): Les paramètres de l'application.
        acheteur (pl.DataFrame): La projection acheteur
            (colonnes annee, mensualite_totale, charges_possession).

    Returns:
        pl.DataFrame: colonnes annee, revenus_mensuels, mensualite_totale,
            credits_en_cours, charges_possession, taux_endettement, reste_a_vivre.
    """
    annuel = acheteur.group_by("annee", maintain_order=True).agg(
        pl.col("mensualite_totale").max(),
        pl.col("charges_possession").first(),
    )

    lignes = []
    for annee, mensualite, charges in annuel.select(
        "annee", "mensualite_totale", "charges_possession"
    ).iter_rows():
        revenus = p.revenus_nets_mensuels * (1 + p.evolution_revenus) ** (annee - 1)
        lignes.append(
            {
                "annee": annee,
                "revenus_mensuels": revenus,
                "mensualite_totale": mensualite,
                "credits_en_cours": p.credits_en_cours,
                "charges_possession": charges,
                "charges_courantes": p.charges_courantes,
                "taux_endettement": capacite.taux_endettement(
                    mensualite, revenus, p.credits_en_cours
                ),
                "reste_a_vivre": capacite.reste_a_vivre(
                    mensualite,
                    revenus,
                    p.credits_en_cours,
                    charges,
                    p.charges_courantes,
                ),
            }
        )

    return pl.DataFrame(
        lignes,
        schema={
            "annee": pl.Int64,
            "revenus_mensuels": pl.Float64,
            "mensualite_totale": pl.Float64,
            "credits_en_cours": pl.Float64,
            "charges_possession": pl.Float64,
            "charges_courantes": pl.Float64,
            "taux_endettement": pl.Float64,
            "reste_a_vivre": pl.Float64,
        },
    )
