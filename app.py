import streamlit as st
import os
from dotenv import load_dotenv
from db import save_message, get_history, init_db
from cache import get_cached_response, set_cached_response
from gemini_client import get_restaurant_response

load_dotenv()
init_db()

# ─── PAGE CONFIG ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Sazón Peru | Restaurantes",
    page_icon="🍽️",
    layout="wide",
)

# ─── CUSTOM CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;700;900&family=DM+Sans:wght@300;400;500&display=swap');

:root {
    --gold: #C9A84C;
    --deep: #1A0A00;
    --warm: #2D1B00;
    --cream: #FDF6E3;
    --accent: #E85D26;
}

html, body, [data-testid="stApp"] {
    background-color: var(--deep) !important;
    color: var(--cream) !important;
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stSidebar"] {
    background: var(--warm) !important;
    border-right: 1px solid rgba(201,168,76,0.2);
}

.main-header {
    text-align: center;
    padding: 2rem 0 1rem;
    border-bottom: 1px solid rgba(201,168,76,0.3);
    margin-bottom: 2rem;
}

.main-header h1 {
    font-family: 'Playfair Display', serif;
    font-size: 3rem;
    font-weight: 900;
    background: linear-gradient(135deg, #C9A84C, #E8C97A, #C9A84C);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0;
    letter-spacing: -1px;
}

.main-header p {
    color: rgba(253,246,227,0.6);
    font-size: 1rem;
    margin: 0.5rem 0 0;
    letter-spacing: 3px;
    text-transform: uppercase;
    font-weight: 300;
}

.category-pill {
    display: inline-block;
    padding: 6px 16px;
    margin: 4px;
    border-radius: 20px;
    border: 1px solid rgba(201,168,76,0.4);
    font-size: 0.8rem;
    color: var(--gold);
    cursor: pointer;
    transition: all 0.2s;
    background: rgba(201,168,76,0.08);
}

.category-pill:hover {
    background: rgba(201,168,76,0.2);
}

[data-testid="stChatMessage"] {
    background: transparent !important;
}

[data-testid="stChatMessageContent"] {
    background: rgba(45,27,0,0.6) !important;
    border: 1px solid rgba(201,168,76,0.15) !important;
    border-radius: 12px !important;
    color: var(--cream) !important;
}

[data-testid="stChatInput"] textarea {
    background: rgba(45,27,0,0.8) !important;
    border: 1px solid rgba(201,168,76,0.4) !important;
    color: var(--cream) !important;
    border-radius: 12px !important;
}

.suggestion-box {
    background: rgba(45,27,0,0.5);
    border: 1px solid rgba(201,168,76,0.2);
    border-radius: 12px;
    padding: 1rem 1.2rem;
    margin: 0.4rem 0;
    cursor: pointer;
    transition: all 0.2s ease;
    font-size: 0.9rem;
}

.suggestion-box:hover {
    border-color: var(--gold);
    background: rgba(201,168,76,0.1);
}

.stButton button {
    background: linear-gradient(135deg, #C9A84C, #A67C30) !important;
    color: var(--deep) !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    font-family: 'DM Sans', sans-serif !important;
}

.stButton button:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 15px rgba(201,168,76,0.3) !important;
}

.sidebar-section {
    margin-bottom: 1.5rem;
}

.sidebar-title {
    font-family: 'Playfair Display', serif;
    color: var(--gold);
    font-size: 1.1rem;
    font-weight: 700;
    margin-bottom: 0.8rem;
}

hr {
    border-color: rgba(201,168,76,0.2) !important;
}
</style>
""", unsafe_allow_html=True)

# ─── HEADER ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>🍽️ Sazón Perú</h1>
    <p>Descubre los mejores restaurantes del Perú</p>
</div>
""", unsafe_allow_html=True)

# ─── SIDEBAR ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-title">🗂️ Buscar por plato</div>', unsafe_allow_html=True)

    categorias = {
        "🐟 Ceviche & Mariscos": "ceviche y mariscos",
        "🥩 Lomo Saltado & Carnes": "lomo saltado y carnes",
        "🍗 Pollo a la Brasa": "pollo a la brasa",
        "✨ Fusión & Gourmet": "comida fusión y gourmet",
        "🍲 Caldos & Sopas": "caldos y sopas peruanas",
        "🫔 Anticuchos & Parrillas": "anticuchos y parrilla",
        "🍰 Postres Peruanos": "postres y dulces peruanos",
    }

    selected_cat = None
    for label, query in categorias.items():
        if st.button(label, key=f"cat_{query}", use_container_width=True):
            selected_cat = query

    st.markdown("---")
    st.markdown('<div class="sidebar-title">🏙️ Ciudad</div>', unsafe_allow_html=True)
    ciudad = st.selectbox(
        "Filtrar por ciudad",
        ["Todo el Perú", "Lima", "Cusco", "Arequipa", "Trujillo", "Piura", "Iquitos", "Puno", "Chiclayo", "Huancayo"],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown('<div class="sidebar-title">🗑️ Sesión</div>', unsafe_allow_html=True)
    if st.button("Nueva conversación", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# ─── SUGERENCIAS INICIALES ───────────────────────────────────────────────────────
SUGERENCIAS = [
    "¿Cuáles son los mejores cevicherías de Lima?",
    "Recomiéndame restaurantes de lomo saltado en Cusco",
    "¿Dónde comer el mejor pollo a la brasa en Arequipa?",
    "Los mejores restaurantes gourmet del Perú con dirección",
    "Anticuchos auténticos en Lima, ¿dónde ir?",
]

# ─── CHAT HISTORY ────────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    history = get_history(limit=20)
    st.session_state.messages = [
        {"role": role, "content": content} for role, content in history
    ]

# ─── MOSTRAR SUGERENCIAS SI NO HAY MENSAJES ──────────────────────────────────────
if not st.session_state.messages:
    st.markdown("#### 💡 Prueba preguntando...")
    cols = st.columns(2)
    for i, sug in enumerate(SUGERENCIAS):
        with cols[i % 2]:
            st.markdown(f'<div class="suggestion-box">💬 {sug}</div>', unsafe_allow_html=True)
    st.markdown("")

# ─── MOSTRAR MENSAJES ────────────────────────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ─── PROCESAR CATEGORIA SELECCIONADA DESDE SIDEBAR ───────────────────────────────
if selected_cat:
    ciudad_str = f" en {ciudad}" if ciudad != "Todo el Perú" else " en todo el Perú"
    prompt = f"Muéstrame los mejores restaurantes de {selected_cat}{ciudad_str}, con dirección y por qué son especiales."
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("🔍 Buscando los mejores restaurantes..."):
            cached = get_cached_response(prompt)
            if cached:
                response_text = cached
            else:
                response_text = get_restaurant_response(prompt, ciudad)
                set_cached_response(prompt, response_text)
        st.markdown(response_text)

    st.session_state.messages.append({"role": "assistant", "content": response_text})
    save_message("user", prompt)
    save_message("assistant", response_text)
    st.rerun()

# ─── CHAT INPUT ──────────────────────────────────────────────────────────────────
if prompt := st.chat_input("¿Qué plato o ciudad peruanos quieres explorar?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    save_message("user", prompt)

    with st.chat_message("assistant"):
        with st.spinner("🔍 Buscando restaurantes..."):
            cached = get_cached_response(prompt)
            if cached:
                response_text = cached
            else:
                ciudad_ctx = ciudad if ciudad != "Todo el Perú" else None
                response_text = get_restaurant_response(prompt, ciudad_ctx)
                set_cached_response(prompt, response_text)
        st.markdown(response_text)

    st.session_state.messages.append({"role": "assistant", "content": response_text})
    save_message("assistant", response_text)
