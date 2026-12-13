from babel.numbers import format_currency


def p_neg(valeur: float) -> str:
    return f":red[**{format_currency(valeur, currency='EUR', locale='fr_FR')}**]"


def p_pos(valeur: float) -> str:
    return f":green[**{format_currency(valeur, currency='EUR', locale='fr_FR')}**]"
