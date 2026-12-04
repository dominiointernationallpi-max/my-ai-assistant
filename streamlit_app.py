
import streamlit as st
from openai import OpenAI

# CONFIGURACIÓN
st.set_page_config(
    page_title="DOMINIO AI",
    page_icon="🌐",
    layout="wide"
)

# IDENTIDAD
st.title("🌐 DOMINIO AI")
st.caption("Tu inteligencia artificial personal")

SYSTEM_PROMPT = """
Eres DOMINIO AI, un asistente inteligente, privado y versátil.
Tu objetivo es ayudar al usuario a pensar, investigar,
resolver problemas, crear proyectos y aprender.
Responde en el idioma del usuario, con claridad y precisión.
Sé práctico, organizado y directo.
"""

# BARRA LATERAL
with st.sidebar:
    st.title("DOMINIO AI")
    st.write("Centro de control")

    api_key = st.text_input(
        "Clave API de OpenAI",
        type="password",
        help="Introduce tu clave API. No la escribas dentro del código."
    )

    st.divider()

    if st.button("Nueva conversación", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.caption("DOMINIO AI · Versión inicial")

# HISTORIAL
if "messages" not in st.session_state:
    st.session_state.messages = []

# MOSTRAR CONVERSACIÓN
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ENTRADA DEL USUARIO
prompt = st.chat_input("¿En qué puedo ayudarte?")

if prompt:
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    if not api_key:
        st.warning("Introduce tu clave API de OpenAI en el panel lateral.")
    else:
        with st.chat_message("assistant"):
            with st.spinner("DOMINIO AI está pensando..."):
                try:
                    client = OpenAI(api_key=api_key)

                    response = client.chat.completions.create(
                        model="gpt-4.1-mini",
                        messages=[
                            {"role": "system", "content": SYSTEM_PROMPT},
                            *st.session_state.messages
                        ]
                    )

                    answer = response.choices[0].message.content
                    st.markdown(answer)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                except Exception as error:
                    st.error(f"No se pudo conectar con la IA: {error}")

