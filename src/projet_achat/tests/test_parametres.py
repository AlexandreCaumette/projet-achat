from dataclasses import fields

from projet_achat.core.parametres import Parametres
from projet_achat.ui.aide import AIDE


def test_aide_ne_reference_que_des_champs_existants():
    noms = {f.name for f in fields(Parametres)}
    assert set(AIDE) <= noms
