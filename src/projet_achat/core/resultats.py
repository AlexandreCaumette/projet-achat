from dataclasses import dataclass

import polars as pl


@dataclass(frozen=True, eq=False)
class Resultats:
    # Coûts
    frais_notaire: float
    cout_total_operation: float
    capital_emprunte: float
    capital_principal: float
    ptz_montant: float

    # Crédit
    mensualite_hors_assurance: float
    mensualite_assurance: float
    mensualite_totale: float
    cout_total_credit: float
    cout_total_interets: float
    cout_total_assurance: float

    # Capacité
    charges_possession_mensuelles: float
    taux_endettement: float
    reste_a_vivre: float

    # Détail
    tableau_amortissement: pl.DataFrame

    projection_acheteur: pl.DataFrame
    projection_locataire: pl.DataFrame
    comparaison: pl.DataFrame
    projection_capacite: pl.DataFrame
    point_mort_mois: int | None
    ecart_final: float

    @property
    def tableau_amortissement_annuel(self) -> pl.DataFrame:
        """
        Retourne le tableau d'amortissement regroupé par année.

        Returns:
            pl.DataFrame: Tableau d'amortissement annuel.
        """
        return (
            self.tableau_amortissement.with_columns(
                ((pl.col("mois") - 1) // 12 + 1).alias("annee")
            )
            .group_by("annee")
            .agg(
                pl.sum("mensualite", "interets", "assurance", "capital_amorti"),
                pl.last("crd"),
            )
            .sort("annee")
        )

    @property
    def horizon_simulation(self) -> int:
        """
        Retourne l'horizon de simulation en années.

        Returns:
            int: Horizon de simulation.
        """
        return int(self.comparaison["mois"].max() // 12)  # type: ignore
