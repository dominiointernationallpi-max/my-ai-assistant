
from aprendizaje import consultar
from lenguaje import normalizar

def razonar(conexion, concepto, visitados=None):

    if visitados is None:
        visitados = set()

    concepto = normalizar(concepto)

    if concepto in visitados:
        return None

    if len(visitados) >= 20:
        return None

    visitados.add(concepto)

    registro = consultar(conexion, concepto)

    if registro is None:
        return None

    significado, tipo = registro

    if tipo == "respuesta":
        return significado

    if tipo == "relacion":
        return razonar(
            conexion,
            significado,
            visitados
        )

    texto = significado.strip()
    limpio = normalizar(texto)

    if limpio.startswith("decir "):
        respuesta = texto.split(" ", 1)[1]

        for final in (
            " a una persona",
            " a alguien",
            " a otra persona"
        ):
            if respuesta.lower().endswith(final):
                respuesta = respuesta[:-len(final)]
                break

        return respuesta.strip().capitalize()

    return None
