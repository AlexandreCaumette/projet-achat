from projet_achat.core.parametres import Parametres


def frais_notaire(
    prix_achat: float,
    neuf_ou_ancien: str,
    taux_neuf: float = 0.025,
    taux_ancien: float = 0.075,
) -> float:
    if neuf_ou_ancien not in ["neuf", "ancien"]:
        raise ValueError("Le bien doit être soit 'neuf' soit 'ancien'.")

    if neuf_ou_ancien == "neuf":
        return prix_achat * taux_neuf
    else:
        return prix_achat * taux_ancien


def cout_total_operation(p: Parametres) -> float:
    frais_notaire_total = frais_notaire(p.prix_achat, p.neuf_ou_ancien)

    return (
        p.prix_achat
        + frais_notaire_total
        + p.travaux
        + p.frais_agence
        + p.mobilier_frais_demenagement
        + p.frais_dossier
        + p.frais_garantie
    )


def capital_emprunte(p: Parametres) -> float:
    return cout_total_operation(p) - p.apport_personnel
