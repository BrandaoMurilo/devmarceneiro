import pandas as pd
import math


class SistemaMarcenaria:
    def __init__(self, ficheiro_csv):
        try:
            self.catalogo = pd.read_csv(ficheiro_csv, encoding='latin-1', sep=';')
            print("✅ Catálogo de MDF carregado com sucesso!")
        except FileNotFoundError:
            print("❌ Erro: Arquivo não encontrado. Verifique o nome e o local.")

    def buscar_mdf(self, termo_busca):
        print(f"\n--- 🔍 Buscando por: '{termo_busca}' ---")
        filtro = self.catalogo['COR'].str.contains(termo_busca, case=False, na=False) | \
                 self.catalogo['MARCA'].str.contains(termo_busca, case=False, na=False)

        resultados = self.catalogo[filtro]
        if resultados.empty:
            print("Nenhum MDF encontrado.")
        else:
            print(resultados[['ID', 'MARCA', 'COR', 'ESPESSURA', 'PRECO_CHAPA']])

    def estimar_consumo_materiais(self, modelo, largura, altura, qtd_gavetas):
        area_frontal = largura * altura

        # Ferragem base (dobradiças, cabideiros, pés, parafusos) s/ contar gavetas
        if modelo == '1':  # Guarda-Roupa
            fator_consumo = 3.5
            ferragem_por_m2 = 80.0
        elif modelo == '2':  # Armário de Cozinha
            fator_consumo = 3.0
            ferragem_por_m2 = 120.0
        elif modelo == '3':  # Painel de TV
            fator_consumo = 1.5
            ferragem_por_m2 = 40.0
        else:
            fator_consumo = 2.5
            ferragem_por_m2 = 80.0

        tamanho_chapa = 5.08  # m² de uma chapa padrão

        # --- CÁLCULO MDF PRINCIPAL (15mm ou 18mm) ---
        # Área frontal x fator de consumo + 0.5m² extra para a caixaria de CADA gaveta
        area_total_15mm = ((area_frontal * fator_consumo) + (qtd_gavetas * 0.5)) * 1.15  # +15% de quebra
        qtd_chapas_principal = math.ceil(area_total_15mm / tamanho_chapa)

        # --- CÁLCULO MDF DE FUNDO (6mm) ---
        # Área frontal do móvel + 0.25m² extra para o fundo de CADA gaveta
        if modelo == '3':  # Painel de TV geralmente não vai fundo de 6mm
            qtd_chapas_fundo = 0
        else:
            area_total_6mm = (area_frontal + (qtd_gavetas * 0.25)) * 1.15
            qtd_chapas_fundo = math.ceil(area_total_6mm / tamanho_chapa)

        # --- CÁLCULO DE FITAS DE BORDA ---
        qtd_fitas = math.ceil(qtd_chapas_principal / 1.5)

        # --- CÁLCULO DE FERRAGENS ---
        # Custo base da área + R$ 60 por gaveta (Corrediça Telescópica + Puxador + Parafusos)
        custo_ferragens = (area_frontal * ferragem_por_m2) + (qtd_gavetas * 60.0)

        return qtd_chapas_principal, qtd_chapas_fundo, qtd_fitas, custo_ferragens

    def calcular_orcamento_completo(self, id_mdf_principal, id_mdf_fundo, qtd_chapas_principal, qtd_chapas_fundo,
                                    qtd_fitas, custo_ferragens, margem_lucro):
        # 1. Busca o MDF Principal
        mdf_1 = self.catalogo[self.catalogo['ID'] == id_mdf_principal.upper()]
        if mdf_1.empty:
            print(f"❌ Erro: ID principal '{id_mdf_principal}' não encontrado.")
            return

        nome_cor_1 = mdf_1['COR'].values[0]
        marca_1 = mdf_1['MARCA'].values[0]
        preco_chapa_1 = float(str(mdf_1['PRECO_CHAPA'].values[0]).replace(',', '.'))
        preco_fita = float(str(mdf_1['PRECO_FITA'].values[0]).replace(',', '.'))

        custo_chapas_principal = preco_chapa_1 * qtd_chapas_principal
        custo_fitas = preco_fita * qtd_fitas

        # 2. Busca o MDF de Fundo (se houver)
        custo_chapas_fundo = 0.0
        nome_fundo = "Sem fundo"

        if qtd_chapas_fundo > 0 and id_mdf_fundo != "":
            mdf_2 = self.catalogo[self.catalogo['ID'] == id_mdf_fundo.upper()]
            if not mdf_2.empty:
                nome_cor_2 = mdf_2['COR'].values[0]
                preco_chapa_2 = float(str(mdf_2['PRECO_CHAPA'].values[0]).replace(',', '.'))
                custo_chapas_fundo = preco_chapa_2 * qtd_chapas_fundo
                nome_fundo = f"{nome_cor_2} ({qtd_chapas_fundo} un)"
            else:
                print(f"⚠️ Aviso: ID de Fundo '{id_mdf_fundo}' não encontrado. O fundo não será cobrado.")

        # 3. Matemática Final
        custo_total_material = custo_chapas_principal + custo_chapas_fundo + custo_fitas + custo_ferragens
        valor_lucro = custo_total_material * (margem_lucro / 100)
        preco_venda = custo_total_material + valor_lucro

        # 4. Impressão do Relatório
        print(f"\n--- 🧮 RELATÓRIO DE ORÇAMENTO ---")
        print(f"Estrutura Principal (15/18mm): {marca_1} - {nome_cor_1}")
        print(f"  - Chapas Estimadas ({qtd_chapas_principal} un): R$ {custo_chapas_principal:.2f}")

        if qtd_chapas_fundo > 0:
            print(f"Fundo do Móvel (6mm): {nome_fundo}")
            print(f"  - Chapas Estimadas ({qtd_chapas_fundo} un): R$ {custo_chapas_fundo:.2f}")

        print(f"Acabamento:")
        print(f"  - Fitas Estimadas ({qtd_fitas} rolos): R$ {custo_fitas:.2f}")
        print(f"Ferragens (Incluindo gavetas se houver):")
        print(f"  - Estimativa Total: R$ {custo_ferragens:.2f}")
        print("-" * 40)
        print(f"Custo Total de Materiais: R$ {custo_total_material:.2f}")
        print(f"Sua Mão de Obra/Lucro ({margem_lucro}%): R$ {valor_lucro:.2f}")
        print("=" * 40)
        print(f"🏆 PREÇO DE VENDA PARA O CLIENTE: R$ {preco_venda:.2f}")
        print("=" * 40)

    def iniciar_menu(self):
        while True:
            print("\n" + "=" * 40)
            print("🪵 SISTEMA DE ORÇAMENTOS - MARCENARIA 🪵")
            print("=" * 40)
            print("1. Buscar MDF")
            print("2. Orçamento Automático por Medidas 🚀")
            print("3. Sair")
            print("=" * 40)

            opcao = input("👉 Escolha uma opção: ")

            if opcao == '1':
                termo = input("Digite a cor ou marca: ")
                self.buscar_mdf(termo)

            elif opcao == '2':
                try:
                    print("\n--- Modelos de Móveis ---")
                    print("1. Guarda-Roupa / Roupeiro")
                    print("2. Armário de Cozinha")
                    print("3. Painel de TV (Não usa fundo)")
                    print("4. Outro (Balcão, Mesa, etc)")
                    modelo = input("Escolha o modelo (1 a 4): ")

                    largura = float(input("Largura do móvel em Metros (ex: 2.50): ").replace(',', '.'))
                    altura = float(input("Altura do móvel em Metros (ex: 2.70): ").replace(',', '.'))

                    # NOVA PERGUNTA: GAVETAS
                    qtd_gavetas = int(input("Quantidade de Gavetas (0 se não tiver): "))

                    print("\n--- IDs dos Materiais ---")
                    id_mdf = input("ID do MDF Principal - 15mm/18mm (ex: BRN-CAR-DE): ")

                    id_mdf_fundo = ""
                    if modelo != '3':  # Se não for painel, pede o MDF de fundo
                        id_mdf_fundo = input(
                            "ID do MDF de Fundo - 6mm (ex: BRN-BRA-VE) [Deixe em branco se não quiser]: ")

                    lucro = float(input("Sua margem de lucro em % (ex: 120): ").replace(',', '.'))

                    # O sistema faz a estimativa considerando as gavetas
                    chapas_princ, chapas_fundo, fitas, ferragens = self.estimar_consumo_materiais(modelo, largura,
                                                                                                  altura, qtd_gavetas)

                    print("\n💡 CALCULANDO ESTIMATIVAS DE MATERIAIS...")

                    self.calcular_orcamento_completo(id_mdf, id_mdf_fundo, chapas_princ, chapas_fundo, fitas, ferragens,
                                                     lucro)

                except ValueError:
                    print("❌ Erro: Digite as medidas e quantidades corretamente usando números.")

            elif opcao == '3':
                print("Fechando a oficina por hoje... Bom trabalho! 🪚")
                break
            else:
                print("❌ Opção inválida.")


if __name__ == "__main__":
    meu_sistema = SistemaMarcenaria('base_precos.csv')
    meu_sistema.iniciar_menu()