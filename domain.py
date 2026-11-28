"""Valores de esta edición; claves internas V2 salon/curso se conservan."""
import re
import unicodedata

LEVELS = ("1°", "2°", "3°", "4°", "5°")
SECTORS = ("Publico", "Privado")

def key(value):
    plain = unicodedata.normalize("NFKD", str(value or ""))
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in plain if not unicodedata.combining(c)).lower())

def level(value):
    aliases = {}
    for number, grade in enumerate(LEVELS, 1):
        for alias in (str(number), f"{number}o", f"grado{number}", f"grado{number}o",
                      f"{number}grado", f"{number}ogrado", f"sec{number}", f"secundaria{number}"):
            aliases[alias] = grade
    return aliases.get(key(value))

def sector(value):
    return {"publico": SECTORS[0], "publica": SECTORS[0],
            "privado": SECTORS[1], "privada": SECTORS[1]}.get(key(value))

def sector_label(value):
    return "Público" if sector(value) == "Publico" else "Privado"
