import streamlit as st
import google.generativeai as genai
import os

# Configuração da página sempre no topo
st.set_page_config(page_title="CineIA", page_icon="🍿")

# --- CONFIGURAÇÃO DA API ---
# Se for publicar na Web eh essencial proteger a CHAVE.
# Nunca publique com as Chaves Secretas diretamente no codigo do app.
# uma das formas de proteger a chave é utilizar st.secrets no Streamlit
genai.configure(api_key=st.secrets["GOOGLE_API_KEY"])
model = genai.GenerativeModel('gemini-2.5-flash')

# --- GERENCIAMENTO DE ESTADO (SESSION STATE) ---
# Necessário para manter a resposta na tela e permitir o clique no feedback
if 'resposta_ia' not in st.session_state:
    st.session_state.resposta_ia = None

# --- INTERFACE ---
st.title("🍿 \GameIA: Seu Próximo Game")
st.markdown("Descubra jogos baseados em seus gostos, pelo gênero e pelo tempo de duração.")

with st.sidebar:
    st.header("Preferências")
    genero = st.multiselect(
        "Gêneros favoritos:",
        ["Ação", "Drama", "RPG", "Ritmo", "Terror", "Aventura", "Roguelike", "Indie"]
    )
    tempo = st.slider("Duração máxima (horas):", 1, 10, 20)
    mood = st.text_area(
        "Descreva como você está se sentindo ou o que busca no jogo:",
        placeholder="Ex: Quero um jogo de ação com reviravoltas na história."
    )
    botao_recomendar = st.button("Buscar Recomendações")

# --- LÓGICA DE PROCESSAMENTO ---
if botao_recomendar:
    if not mood:
        st.warning("Por favor, descreva o que você jogar!")
    else:
        with st.spinner("Analisando catálogo de jogos..."):
            generos_str = ', '.join(genero) if genero else 'qualquer gênero'

            prompt = f"""
            Você é um especialista em jogos.
            Recomende 3 jogos para alguém que gosta de {generos_str} e que durem até {tempo} horas.
            O usuário descreveu o clima do jogo como: '{mood}'.
            Para cada jogo, forneça: Título, Ano e uma frase curta do porquê combina com o pedido, e se foram idicados a alguma premiação e indique em que categoria concorreram.
            """

            try:
                response = model.generate_content(prompt)
                # Salva a resposta no estado da sessão para não sumir ao clicar no feedback
                st.session_state.resposta_ia = response.text
            except Exception as e:
                st.error(f"Erro ao conectar com a IA: {e}")

# --- EXIBIÇÃO DA RESPOSTA E FEEDBACK ---
# Só exibe se houver uma resposta salva no estado da sessão
if st.session_state.resposta_ia:
    st.success("Aqui estão minhas sugestões:")
    st.markdown("---")
    st.write(st.session_state.resposta_ia)
    
    # Lógica de Feedback
    st.markdown("### Deixe seu feedback:")
    col1, col2 = st.columns(2)

    # Tratamento para não quebrar as colunas do CSV caso haja múltiplos gêneros
    generos_csv = " | ".join(genero) if genero else "Nenhum"
    
    with col1:
        if st.button("👍 Gostei"):
            with open("feedback.csv", "a", encoding="utf-8") as f:
                # Remove quebras de linha do mood para não bagunçar o CSV
                mood_limpo = mood.replace('\n', ' ')
                f.write(f"{mood_limpo},{generos_csv},{tempo},Gostei\n")
            st.success("Obrigado pelo seu feedback positivo!")

    with col2:
        if st.button("👎 Não gostei"):
            with open("feedback.csv", "a", encoding="utf-8") as f:
                mood_limpo = mood.replace('\n', ' ')
                f.write(f"{mood_limpo},{generos_csv},{tempo},Não gostei\n")
            st.info("Feedback registrado. Vamos melhorar!")

st.markdown("---")
st.caption("Desenvolvido na disciplina de Desenvolvimento Full Stack – Sistemas de Informação – Universidade Franciscana (UFN)")