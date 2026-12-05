
import streamlit as st
import sqlite3
from datetime import datetime
from pathlib import Path

# =====================================
# DOMINIO AI - SISTEMA PRINCIPAL
# =====================================

st.set_page_config(
    page_title="DOMINIO AI",
    page_icon="🤖",
    layout="wide"
)

NOMBRE = "DOMINIO AI"
VERSION = "1.0"

# =====================================
# MEMORIA LOCAL
# =====================================

CARPETA = Path("datos_dominio")
CARPETA.mkdir(exist_ok=True)

BASE_DATOS = CARPETA / "memoria.db"


def conectar_memoria():
    conexion = sqlite3.connect(
        BASE_DATOS,
        check_same_thread=False
    )

    conexion.execute("""
        CREATE TABLE IF NOT EXISTS mensajes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rol TEXT NOT NULL,
            contenido TEXT NOT NULL,
            fecha TEXT NOT NULL
        )
    """)

    conexion.commit()
    return conexion


def guardar_mensaje(rol, contenido):
    with conectar_memoria() as conexion:
        conexion.execute(
            """
            INSERT INTO mensajes
            (rol, contenido, fecha)
            VALUES (?, ?, ?)
            """,
            (
                rol,
                contenido,
                datetime.now().isoformat()
            )
        )
        conexion.commit()


def cargar_mensajes():
    with conectar_memoria() as conexion:
        registros = conexion.execute(
            """
            SELECT rol, contenido
            FROM mensajes
            ORDER BY id ASC
            """
        ).fetchall()

    return [
        {"role": rol, "content": contenido}
        for rol, contenido in registros
    ]


def borrar_mensajes():
    with conectar_memoria() as conexion:
        conexion.execute(
            "DELETE FROM mensajes"
        )
        conexion.commit()


# =====================================
# MOTOR DE INTELIGENCIA
# =====================================

def responder_dominio(mensaje, historial):
    """
    Punto de conexión del futuro
    modelo de inteligencia local.

    No utiliza OpenAI ni APIs externas.
    """

    return (
        "He recibido tu mensaje. "
        "Mi sistema de memoria está preparado, "
        "pero todavía necesito que instalemos "
        "mi modelo de inteligencia local "
        "para poder razonar y conversar."
    )


# =====================================
# INTERFAZ
# =====================================

st.title("🤖 DOMINIO AI")

st.caption(
    "Inteligencia personal | "
    "Privacidad | Autonomía"
)

with st.sidebar:
    st.header("⚙️ Sistema")

    st.write("Nombre:", NOMBRE)
    st.write("Versión:", VERSION)

    st.divider()

    st.success("Interfaz disponible")
    st.success("Base de datos SQLite preparada")

    st.warning("Modelo local pendiente")
    st.warning("Voz pendiente")

    st.divider()

    if st.button("🗑️ Borrar conversación"):
        borrar_mensajes()
        st.rerun()


# =====================================
# CONVERSACION
# =====================================

historial = cargar_mensajes()

for mensaje in historial:
    with st.chat_message(mensaje["role"]):
        st.write(mensaje["content"])


entrada = st.chat_input(
    "Escribe tu mensaje a DOMINIO..."
)

if entrada:

    guardar_mensaje("user", entrada)

    with st.chat_message("user"):
        st.write(entrada)

    with st.chat_message("assistant"):

        with st.spinner(
            "DOMINIO está procesando..."
        ):

            respuesta = responder_dominio(
                entrada,
                historial
            )

        st.write(respuesta)

    guardar_mensaje(
        "assistant",
        respuesta
    )


st.divider()

st.caption(
    "DOMINIO AI - Desarrollo independiente"
)
