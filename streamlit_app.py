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


with conectar_memoria() as conexion:
    conexion.execute("""
        CREATE TABLE IF NOT EXISTS conocimientos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            contenido TEXT NOT NULL,
            fecha TEXT NOT NULL
        )
    """)
    conexion.commit()

    respaldo = "\n".join(
        fila[0] for fila in conexion.execute(
            "SELECT contenido FROM conocimientos"
        ).fetchall()
    )

st.sidebar.download_button(
    "Respaldar conocimientos",
    data=respaldo.encode("utf-8"),
    file_name="dominio_memoria.txt",
    mime="text/plain"
)

def responder_dominio(mensaje, historial):
    
    from motor_core import procesar_agustin

    respuesta_agustin = procesar_agustin(
        mensaje,
        conectar_memoria
    )

    if respuesta_agustin is not None:
        return respuesta_agustin


    mensaje = mensaje.strip()

    with conectar_memoria() as conexion:
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS conocimientos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                contenido TEXT NOT NULL,
                fecha TEXT NOT NULL
            )
        """)

        texto = mensaje.lower()

        if texto.startswith(("aprende ", "guarda ", "recuerda ")):
            conocimiento = mensaje.split(" ", 1)[1]

            conexion.execute(
                "INSERT INTO conocimientos (contenido, fecha) VALUES (?, ?)",
                (conocimiento, datetime.now().isoformat())
            )

            conexion.commit()

            return "He aprendido y guardado: " + conocimiento

        registros = conexion.execute(
            "SELECT contenido FROM conocimientos ORDER BY id DESC"
        ).fetchall()

        if texto in ("que sabes", "qué sabes", "qué sabes?", "que sabes?"):
            if registros:
                return "Mis conocimientos:\n\n" + "\n\n".join(
                    r[0] for r in registros
                )

            return "Todavía no tengo conocimientos guardados."

        palabras = [
            p.strip("¿?.,!:;").lower()
            for p in mensaje.split()
            if len(p.strip("¿?.,!:;")) > 3
        ]

        resultados = [
            r[0] for r in registros
            if any(p in r[0].lower() for p in palabras)
        ]

        if resultados:
            return "Esto es lo que he aprendido:\n\n" + "\n\n".join(resultados)

        return "Todavía no conozco esa información. Puedes enseñarme utilizando la palabra Aprende."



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


import streamlit.components.v1 as components

components.html("""
<button onclick="hablar()">
    🔊 Escuchar respuesta
</button>

<script>
function hablar() {
    try {
        const mensajes = window.parent.document.querySelectorAll(
            '[data-testid="stChatMessage"]'
        );

        if (mensajes.length > 0) {
            const texto = mensajes[mensajes.length - 1].innerText;
            const voz = new SpeechSynthesisUtterance(texto);
            voz.lang = "es-ES";
            voz.rate = 1;
            speechSynthesis.cancel();
            speechSynthesis.speak(voz);
        }
    } catch (error) {
        alert("El navegador no permite acceder al mensaje.");
    }
}
</script>
""", height=55)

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
