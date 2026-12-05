
import re
import unicodedata

def normalizar(texto):
    texto = texto.lower().strip()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(
        c for c in texto
        if unicodedata.category(c) != "Mn"
    )
    return re.sub(r"[¿?¡!.,;:]", "", texto)

def interpretar_pronombres(texto, hablante="usuario"):
    pronombres = {
        "yo": hablante,
        "me": hablante,
        "mi": hablante,
        "tu": "DOMINIO",
        "te": "DOMINIO",
        "el": "tercera persona masculina",
        "ella": "tercera persona femenina",
        "nosotros": "grupo del hablante",
        "nosotras": "grupo del hablante",
        "ustedes": "grupo receptor",
        "ellos": "terceras personas",
        "ellas": "terceras personas"
    }

    return [
        pronombres.get(palabra, palabra)
        for palabra in normalizar(texto).split()
    ]

def interpretar(texto):
    limpio = normalizar(texto)

    return {
        "original": texto,
        "normalizado": limpio,
        "palabras": limpio.split(),
        "pronombres": interpretar_pronombres(texto),
        "pregunta": (
            "?" in texto or
            limpio.startswith((
                "que ", "quien ", "como ",
                "cuando ", "donde ", "por que "
            ))
        ),
        "negacion": "no" in limpio.split()
    }
