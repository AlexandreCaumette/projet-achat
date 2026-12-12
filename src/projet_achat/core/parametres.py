from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


@dataclass
class Parametres:
    """
    Classe représentant les paramètres de l'application.
    """

    # 1. Le bien
    prix_achat: float
    neuf_ou_ancien: Literal["neuf", "ancien"]
    travaux: float
    frais_agence: float
    mobilier_frais_demenagement: float

    # 2. Le financement
    apport_personnel: float
    duree_pret: int
    taux_nominal: float
    taux_assurance: float
    frais_dossier: float
    frais_garantie: float

    # 3. La situation
    revenus_nets_mensuels: float
    credits_en_cours: float  # Pour calculer le taux d'endettement
    charges_courantes: float  # Pour calculer le reste à vivre
    loyer_actuel: float
    epargne_disponible: float

    # 4. La possession
    taxe_fonciere_annuelle: float
    charges_copropriete_annuelles: float
    assurance_habitation_annuelle: float
    entretien_annuel: float

    # 5. L'évolution
    evolution_prix_bien: float
    inflation: float
    evolution_revenus: float
    horizon_revente: int
    frais_revente: float
    rendement_epargne: float

    # 6. Le prêt à taux zéro (PTZ)
    ptz_montant: float
    ptz_duree: int
    ptz_differe: int
    ptz_avec_assurance: bool

    @classmethod
    def from_dict(cls, d: dict) -> Parametres:
        return cls(**d)

    def valider(self) -> None:
        if self.apport_personnel > self.prix_achat:
            raise ValueError("L'apport ne peut pas dépasser le prix d'achat.")

        if self.duree_pret <= 0:
            raise ValueError("La durée du prêt doit être supérieure à zéro.")

        if self.apport_personnel > self.epargne_disponible:
            raise ValueError(
                "L'apport personnel ne peut pas être supérieur à l'épargne disponible."
            )

        if self.horizon_revente < 1:
            raise ValueError("L'horizon de revente doit être d'au moins 1 an.")

        if self.evolution_revenus < -1:
            raise ValueError(
                "L'évolution des revenus ne peut pas être inférieure à -100 %."
            )
