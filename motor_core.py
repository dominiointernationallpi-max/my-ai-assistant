
import re

from datetime import datetime
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lenguaje import normalizar, interpretar

from aprendizaje import (
    preparar_memoria,
    aprender,
    consultar,
    conocimientos,
    olvidar
)

from razonamiento import razonar

def procesar_agustin(mensaje, conectar_memoria):

    mensaje = mensaje.strip()
    datos = interpretar(mensaje)
    texto = datos["normalizado"]

    with conectar_memoria() as conexion:

        preparar_memoria(conexion)

        patron = re.match(
            r"^(?:aprende que |corrige que )?"
            r"(?:la palabra )?(.+?) significa (.+)$",
            mensaje,
            re.IGNORECASE
        )

        if patron:
            concepto, significado = patron.groups()

            aprender(
                conexion, concepto, significado
            )

            return (
                f"He aprendido que {concepto} "
                f"significa {significado}."
            )

        patron = re.match(
            r"^cuando diga (.+?), responde (.+)$",
            mensaje,
            re.IGNORECASE
        )

        if patron:
            concepto, respuesta = patron.groups()

            aprender(
                conexion,
                concepto,
                respuesta,
                "respuesta"
            )

            return "He aprendido esa instrucción."

        patron = re.match(
            r"^relaciona (.+?) con (.+)$",
            mensaje,
            re.IGNORECASE
        )

        if patron:
            concepto, relacion = patron.groups()

            aprender(
                conexion,
                concepto,
                relacion,
                "relacion"
            )

            return "He aprendido esa relación."

        if texto.startswith("olvida "):

            concepto = texto.split(" ", 1)[1]

            if olvidar(conexion, concepto):
                return "He retirado ese conocimiento."

            return "No encuentro ese concepto."

        if texto.startswith("yo soy "):

            nombre = mensaje.split(" ", 2)[2]

            aprender(
                conexion,
                "identidad_usuario",
                nombre
            )

            return f"He aprendido que tú eres {nombre}."

        if texto.startswith("tu eres "):

            nombre = mensaje.split(" ", 2)[2]

            aprender(
                conexion,
                "identidad_dominio",
                nombre
            )

            return f"He aprendido que yo soy {nombre}."

        if texto in ("quien soy", "como me llamo"):

            dato = consultar(
                conexion, "identidad_usuario"
            )

            if dato:
                return f"Tú eres {dato[0]}."

            return "Todavía no conozco tu nombre."

        if texto in ("quien eres", "como te llamas"):

            dato = consultar(
                conexion, "identidad_dominio"
            )

            return (
                f"Soy {dato[0]}."
                if dato else "Soy DOMINIO."
            )

        if texto.startswith("que significa "):

            concepto = texto[14:].strip()
            dato = consultar(conexion, concepto)

            if dato:
                return dato[0]

            return None

        if texto == "que aprendiste hoy":

            hoy = datetime.now().date().isoformat()

            filas = conexion.execute("""
                SELECT concepto, significado
                FROM agustin_historial
                WHERE fecha LIKE ?
                ORDER BY id DESC
            """, (hoy + "%",)).fetchall()

            if filas:
                return "\n\n".join(
                    f"{c}: {s}" for c, s in filas
                )

            return "Hoy no tengo nuevas enseñanzas registradas."

        if texto == "que sabe agustin":

            filas = conocimientos(conexion)

            if filas:
                return "\n\n".join(
                    f"{c}: {s}" for c, s in filas
                )

            return "Todavía no tengo conocimientos nuevos."

        if datos["negacion"]:
            return None

        respuesta = razonar(conexion, texto)

        if respuesta is not None:
            return respuesta

        return None
