
import streamlit as st
from openai import OpenAI

st.set_page_config(page_title="DOMINIO AI", page_icon="🤖")

st.title("🤖 DOMINIO AI")
st.write("Tu asistente con inteligencia de OpenAI")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

prompt = st.chat_input("Escribe tu mensaje...")

if prompt:
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.write(prompt)

    try:
        client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

        response = client.responses.create(
            model="gpt-4.1-mini",
            instructions="Eres DOMINIO AI, un asistente amable, inteligente y práctico. Responde en español.",
            input=st.session_state.messages
        )

        answer = response.output_text

    except Exception as e:
        answer = f"Error de conexión: {e}"

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

    with st.chat_message("assistant"):
        st.write(answer)


