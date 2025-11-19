import streamlit as st
import os
import time
import pandas as pd
from pytrends.request import TrendReq
import google.generativeai as genai
from dotenv import load_dotenv

# --- 1. CONFIGURAÇÃO DA PÁGINA (Obrigatório ser a primeira linha) ---
st.set_page_config(
    page_title="BRAINET Engine",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 2. ESTILOS VISUAIS (CSS) ---
st.markdown("""
<style>
    .stButton>button {
        width: 100%;
        background-color: #FF4B4B;
        color: white;
        font-weight: bold;
        border-radius: 10px;
        height: 3em;
        font-size: 18px;
    }
    .script-box {
        background-color: #1E1E1E;
        padding: 25px;
        border-radius: 15px;
        border-left: 5px solid #FF4B4B;
        color: #E0E0E0;
        font-family: 'Courier New', Courier, monospace;
        white-space: pre-wrap; /* Mantém a formatação */
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
    }
    h1, h2, h3 {
        color: #FF4B4B;
    }
</style>
""", unsafe_allow_html=True)

# --- 3. CARREGAR CHAVES E CONFIGURAÇÕES ---
load_dotenv()
# Tenta pegar do arquivo .env (local) ou dos Secrets do Streamlit (nuvem)
api_key = os.getenv("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")

# --- 4. BARRA LATERAL (Configurações) ---
with st.sidebar:
    st.title("⚙️ Painel de Controle")
    st.markdown("---")
    
    # Verificação da API
    if api_key:
        st.success("✅ Gemini Conectado")
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
    else:
        st.error("❌ Falta a Chave API!")
        st.info("Adicione GEMINI_API_KEY nos 'Secrets' do Streamlit.")
        st.stop()
    
    st.markdown("---")
    target_geo = st.selectbox("📍 Região", ["BR", "US", "PT"], index=0)
    content_tone = st.select_slider("🎚️ Tom de Voz", options=["Sério", "Místico", "Divertido", "Provocativo"], value="Místico")
    st.markdown("---")
    st.caption("Sistema v2.0 | EVAD")

# --- 5. DADOS DE SEGURANÇA (Fallback) ---
# Usado se o Google Trends bloquear a conexão (comum em servidores nuvem)
FALLBACK_TRENDS = [
    "Burnout Digital", "Dopamina Detox", "Minimalismo Essencial", 
    "Ansiedade Climática", "Produtividade Tóxica", "Biohacking Simples",
    "Rotina da Manhã", "Inteligência Artificial no Trabalho", "Meditação Ativa"
]

# --- 6. FUNÇÕES DE INTELIGÊNCIA ---

@st.cache_data(ttl=3600) # Memoriza por 1 hora para não bloquear
def get_real_trends(geo):
    """Busca tendências no Google Trends ou usa dados de backup."""
    try:
        pytrends = TrendReq(hl='pt-BR', tz=180, timeout=(10,25))
        kw_list = ["Saúde Mental", "Produtividade", "Bem-estar"]
        trends = []
        
        with st.spinner('🛰️ Sondando o inconsciente coletivo...'):
            pytrends.build_payload(kw_list, cat=0, timeframe='now 7-d', geo=geo)
            related = pytrends.related_queries()
            
            for kw in kw_list:
                if related[kw]['top'] is not None:
                    # Pega top 3 de cada termo
                    top_terms = related[kw]['top'].head(3)['query'].tolist()
                    trends.extend(top_terms)
            
            time.sleep(1) # Pausa técnica
            
        if not trends: return FALLBACK_TRENDS
        return list(set(trends))

    except Exception:
        # Se der erro, retorna o backup silenciosamente
        return FALLBACK_TRENDS

def generate_script(trend, tone):
    """Usa o Gemini para escrever o roteiro."""
    prompt = f"""
    Aja como o Estrategista Chefe da BRAINET.
    Crie um roteiro viral de 45-60s (Reels/TikTok).
    
    TEMA: {trend}
    TOM: {tone}
    
    ESTRUTURA:
    1. GANCHO (3s): Frase chocante/visual forte.
    2. DOR: Valide o sentimento do usuário.
    3. VIRADA: Insight filosófico ou científico (Era de Aquário).
    4. SOLUÇÃO: Conexão prática com autoconhecimento.
    5. CTA: Chamada misteriosa para o link da bio.
    
    SAÍDA: Apenas o texto do roteiro formatado.
    """
    
    try:
        with st.spinner(f'🧪 Transmutando "{trend}" em ouro...'):
            response = model.generate_content(prompt)
            return response.text
    except Exception as e:
        return f"Erro: {str(e)}"

# --- 7. INTERFACE PRINCIPAL ---

st.title("🧠 BRAINET Engine")
st.markdown("#### O Motor de Inteligência Artificial da EVAD")

col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("1. Radar")
    trends_list = get_real_trends(target_geo)
    
    selected_trend = st.radio(
        "Tendências Detectadas:",
        options=trends_list,
        index=0
    )
    
    st.write("---")
    if st.button("✨ GERAR ROTEIRO", type="primary"):
        result = generate_script(selected_trend, content_tone)
        st.session_state['script'] = result
        st.session_state['trend'] = selected_trend

with col2:
    st.subheader("2. Resultado")
    
    if 'script' in st.session_state:
        # Exibe o roteiro dentro da caixa estilizada
        st.markdown(f"""
        <div class="script-box">
            <h3>🎬 Tema: {st.session_state['trend']}</h3>
            {st.session_state['script'].replace(chr(10), '<br>')}
        </div>
        """, unsafe_allow_html=True)
        
        st.write("---")
        st.download_button(
            label="💾 Baixar Roteiro",
            data=st.session_state['script'],
            file_name=f"roteiro_{st.session_state['trend']}.txt"
        )
