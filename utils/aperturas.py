ECO_GROUPS = ("Abiertas", "Semiabiertas", "Cerradas", "Semicerradas", "Flanco")

NEGRAS_MARCAS = ("Defense", "Declined", "Accepted", "Countergambit", "Counterattack")
NEGRAS_EXTRA = ("Englund Gambit", "Benko Gambit", "Latvian Gambit", "Elephant Gambit")


def eco_group(codigo_eco) -> str:
    codigo = str(codigo_eco)
    if len(codigo) != 3 or codigo[0] not in "ABCDE" or not codigo[1:].isdigit():
        return "sin dato"
    letra, numero = codigo[0], int(codigo[1:])
    if letra == "A":
        return "Flanco" if numero < 40 else "Semicerradas"
    if letra == "B":
        return "Semiabiertas"
    if letra == "C":
        return "Semiabiertas" if numero < 20 else "Abiertas"
    if letra == "D":
        return "Cerradas" if numero < 70 else "Semicerradas"
    return "Semicerradas"


def opening_side(nombre_familia) -> str:
    nombre = str(nombre_familia)
    if nombre in NEGRAS_EXTRA or any(m in nombre for m in NEGRAS_MARCAS):
        return "negras"
    return "blancas"


DESENLACES = {
    "jaque mate": ("Das mate", "Recibes mate"),
    "abandono": ("Rival abandona", "Abandonas"),
    "tiempo": ("Ganas por tiempo", "Pierdes por tiempo"),
}


def desenlace(resultado, motivo_fin, color: str) -> str:
    if resultado == "1/2-1/2":
        return "Tablas"
    if resultado not in ("1-0", "0-1") or motivo_fin not in DESENLACES:
        return "Otro"
    gana = resultado == ("1-0" if color == "blancas" else "0-1")
    return DESENLACES[motivo_fin][0 if gana else 1]
