import streamlit as st
import pandas as pd
import math

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(page_title="Orçamentos Marcenaria", page_icon="🪵", layout="centered")


# --- FUNÇÃO PARA CARREGAR O CATÁLOGO ---
# O @st.cache_data faz o sistema memorizar a planilha, deixando o app super rápido
@st.cache_data
def carregar_catalogo():
    try:
        return pd.read_csv('base_precos.csv', encoding='latin-1', sep=';')
    except Exception as e:
        st.error(f"Erro ao carregar a planilha de preços: {e}")
        return pd.DataFrame()


df_catalogo = carregar_catalogo()


# --- LÓGICA DE ESTIMATIVA (A nossa Regra de Ouro) ---
def estimar_consumo(modelo, largura, altura, qtd_gavetas):
    area_frontal = largura * altura

    if modelo == 'Guarda-Roupa / Roupeiro':
        fator_consumo = 3.5
        ferragem_por_m2 = 80.0
    elif modelo == 'Armário de Cozinha':
        fator_consumo = 3.0
        ferragem_por_m2 = 120.0
    elif modelo == 'Painel de TV':
        fator_consumo = 1.5
        ferragem_por_m2 = 40.0
    else:
        fator_consumo = 2.5
        ferragem_por_m2 = 80.0

    tamanho_chapa = 5.08

    # Chapas 15/18mm
    area_total_15mm = ((area_frontal * fator_consumo) + (qtd_gavetas * 0.5)) * 1.15
    qtd_chapas_principal = math.ceil(area_total_15mm / tamanho_chapa)

    # Chapas 6mm (Fundo)
    if modelo == 'Painel de TV':
        qtd_chapas_fundo = 0
    else:
        area_total_6mm = (area_frontal + (qtd_gavetas * 0.25)) * 1.15
        qtd_chapas_fundo = math.ceil(area_total_6mm / tamanho_chapa)

    # Fitas e Ferragens
    qtd_fitas = math.ceil(qtd_chapas_principal / 1.5)
    custo_ferragens = (area_frontal * ferragem_por_m2) + (qtd_gavetas * 60.0)

    return qtd_chapas_principal, qtd_chapas_fundo, qtd_fitas, custo_ferragens


# --- INTERFACE DO APLICATIVO WEB ---
st.title("🪵 Sistema de Orçamentos")
st.markdown("Bem-vindo à sua prancheta digital. Selecione uma opção abaixo:")

# Criação de "Abas" para separar a busca do orçamento
aba_orcamento, aba_busca = st.tabs(["🚀 Orçamento Automático", "🔍 Buscar MDF no Catálogo"])

# ==========================================
# ABA 1: ORÇAMENTO AUTOMÁTICO
# ==========================================
with aba_orcamento:
    st.header("Novo Projeto")

    # Criando colunas para organizar os campos na tela
    col1, col2 = st.columns(2)

    with col1:
        modelo_selecionado = st.selectbox("Modelo do Móvel",
                                          ['Guarda-Roupa / Roupeiro', 'Armário de Cozinha', 'Painel de TV',
                                           'Outro (Balcão, Mesa)'])
        largura_m = st.number_input("Largura (Metros)", min_value=0.1, value=2.0, step=0.1)
        altura_m = st.number_input("Altura (Metros)", min_value=0.1, value=2.6, step=0.1)
        gavetas = st.number_input("Quantidade de Gavetas", min_value=0, value=0, step=1)

    with col2:
        # Preenche as opções de seleção com o que tem na planilha
        lista_mdf = df_catalogo['ID'].tolist() if not df_catalogo.empty else []

        mdf_principal = st.selectbox("MDF Principal (Caixaria/Portas)", lista_mdf)

        # O painel não usa fundo, então escondemos a opção
        if modelo_selecionado != 'Painel de TV':
            # Adicionamos uma opção vazia para caso o cliente não queira fundo
            opcoes_fundo = ["Nenhum (Sem fundo)"] + lista_mdf
            mdf_fundo = st.selectbox("MDF de Fundo (6mm)", opcoes_fundo)
        else:
            mdf_fundo = "Nenhum (Sem fundo)"

        margem_lucro = st.number_input("Margem de Lucro (%)", min_value=0, value=120, step=5)

    # Botão de Calcular
    if st.button("🧮 Calcular Orçamento", type="primary"):
        if df_catalogo.empty:
            st.error("O catálogo está vazio ou com erro.")
        else:
            # 1. Busca os preços do MDF escolhido
            linha_princ = df_catalogo[df_catalogo['ID'] == mdf_principal].iloc[0]
            preco_chapa_princ = float(str(linha_princ['PRECO_CHAPA']).replace(',', '.'))
            preco_fita = float(str(linha_princ['PRECO_FITA']).replace(',', '.'))

            preco_chapa_fundo = 0.0
            if mdf_fundo != "Nenhum (Sem fundo)":
                linha_fundo = df_catalogo[df_catalogo['ID'] == mdf_fundo].iloc[0]
                preco_chapa_fundo = float(str(linha_fundo['PRECO_CHAPA']).replace(',', '.'))

            # 2. Faz a estimativa de materiais
            c_princ, c_fundo, fitas, ferragens = estimar_consumo(modelo_selecionado, largura_m, altura_m, gavetas)

            # 3. Matemática do dinheiro
            custo_mdf_princ = c_princ * preco_chapa_princ
            custo_mdf_fundo = c_fundo * preco_chapa_fundo
            custo_fitas = fitas * preco_fita

            custo_total_material = custo_mdf_princ + custo_mdf_fundo + custo_fitas + ferragens
            lucro_reais = custo_total_material * (margem_lucro / 100)
            preco_venda = custo_total_material + lucro_reais

            # 4. Mostrando os resultados na tela de forma elegante
            st.divider()
            st.subheader("📋 Relatório de Materiais (Estimativa)")

            st.markdown(
                f"**Estrutura Principal:** {c_princ} chapas de {linha_princ['MARCA']} {linha_princ['COR']} - **R$ {custo_mdf_princ:.2f}**")
            if c_fundo > 0:
                st.markdown(
                    f"**Fundo do Móvel:** {c_fundo} chapas de {linha_fundo['COR']} - **R$ {custo_mdf_fundo:.2f}**")
            st.markdown(f"**Acabamento:** {fitas} rolos de fita de borda - **R$ {custo_fitas:.2f}**")
            st.markdown(f"**Ferragens e Acessórios:** Estimativa (inclui gavetas) - **R$ {ferragens:.2f}**")

            st.divider()

            # Caixas de destaque para os valores finais
            col_res1, col_res2, col_res3 = st.columns(3)
            col_res1.metric(label="Custo de Materiais", value=f"R$ {custo_total_material:.2f}")
            col_res2.metric(label=f"Sua Margem ({margem_lucro}%)", value=f"R$ {lucro_reais:.2f}")
            col_res3.metric(label="Preço de Venda Final", value=f"R$ {preco_venda:.2f}")

            st.success("Orçamento gerado com sucesso! Pode tirar print ou passar o valor para o cliente.")

# ==========================================
# ABA 2: BUSCAR MDF (Catálogo)
# ==========================================
with aba_busca:
    st.header("Pesquisar no Catálogo")
    termo = st.text_input("Digite o nome da cor ou marca para buscar (ex: Carvalho):")

    if termo:
        filtro = df_catalogo['COR'].str.contains(termo, case=False, na=False) | \
                 df_catalogo['MARCA'].str.contains(termo, case=False, na=False)
        resultados = df_catalogo[filtro]

        if resultados.empty:
            st.warning("Nenhum MDF encontrado com esse nome.")
        else:
            # Exibe os dados em uma tabela interativa bonita
            st.dataframe(resultados[['ID', 'MARCA', 'COR', 'ESPESSURA', 'PRECO_CHAPA']], use_container_width=True)