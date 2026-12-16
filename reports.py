import openpyxl
from openpyxl.styles import Border, Side, Font, Alignment
from database import buscar_por_data, consultar_semanal_fixos
import os
import sys


def obter_pasta_base():
    """Retorna a pasta do executável (.exe) ou a pasta do script em desenvolvimento."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def formatar_dia_mes(texto_data):
    """Converte '14-12-2026' em '14/12' e '10-12-2026 a 15-12-2026' em '10/12 a 15/12'."""
    if " a " in texto_data:
        inicio, fim = texto_data.split(" a ")
        return f"{inicio[:5].replace('-', '/')} a {fim[:5].replace('-', '/')}"
    return texto_data[:5].replace("-", "/")


def desenhar_blocos(aba, registros):
    """
    Desenha os blocos verticais de cada motoboy na aba informada,
    calibrados para bobina térmica de 80mm (margens de 1 cm) com fonte 14pt.
    """
    # Configuração de página para Bematech 80mm (margens de 1 cm = 0.39 polegadas)
    aba.page_setup.paperWidth = "80mm"
    aba.page_setup.paperHeight = "297mm"
    aba.page_margins.left = 0.39
    aba.page_margins.right = 0.39
    aba.page_margins.top = 0.20
    aba.page_margins.bottom = 0.20
    aba.page_margins.header = 0.0
    aba.page_margins.footer = 0.0

    aba.sheet_properties.pageSetUpPr.fitToPage = True
    aba.page_setup.fitToWidth = 1
    aba.page_setup.fitToHeight = 0

    lado_fino = Side(style="thin", color="000000")
    borda_completa = Border(
        left=lado_fino, right=lado_fino, top=lado_fino, bottom=lado_fino
    )
    fonte_cabecalho = Font(size=14, bold=True)
    fonte_corpo = Font(size=14)
    alinhamento_direita = Alignment(horizontal="right", vertical="center")
    alinhamento_esquerda = Alignment(horizontal="left", vertical="center")
    alinhamento_centro = Alignment(horizontal="center", vertical="center")

    linha_atual = 1

    for reg in registros:
        _, nome, data, taxa, entregas, km_total, diaria, total, tipo = reg
        data_curta = formatar_dia_mes(data)

        if tipo == "fixo":
            linhas_cartao = [
                (nome.upper(), data_curta, None),
                ("Taxa", taxa, "R$ #,##0.00"),
                ("Entregas", entregas, "0"),
                ("Total", total, "R$ #,##0.00"),
                ("KM Total", km_total, "0"),
            ]
        else:
            linhas_cartao = [
                (nome.upper(), data_curta, None),
                ("Diária", diaria, "R$ #,##0.00"),
                ("Taxa", taxa, "R$ #,##0.00"),
                ("Entregas", entregas, "0"),
                ("Total", total, "R$ #,##0.00"),
            ]

        for indice, (rotulo, valor, formato_num) in enumerate(linhas_cartao):
            celula_a = aba.cell(row=linha_atual, column=1, value=rotulo)
            celula_b = aba.cell(row=linha_atual, column=2, value=valor)

            celula_a.border = borda_completa
            celula_b.border = borda_completa
            aba.row_dimensions[linha_atual].height = 24

            if indice == 0:
                celula_a.font = fonte_cabecalho
                celula_b.font = fonte_cabecalho
                celula_a.alignment = alinhamento_esquerda
                celula_b.alignment = alinhamento_centro
            else:
                celula_a.font = fonte_corpo
                celula_b.font = fonte_corpo
                celula_a.alignment = alinhamento_esquerda
                if formato_num:
                    celula_b.number_format = formato_num

            linha_atual += 1

        linha_atual += 1

    # Larguras ajustadas para fonte 14pt não cortar nem exibir "###"
    aba.column_dimensions["A"].width = 18
    aba.column_dimensions["B"].width = 15


def gerar_relatorio_diario(data_busca):
    """Gera o arquivo Excel do dia com duas abas (Fixos e Extras)."""
    registros = buscar_por_data(data_busca)

    if not registros:
        print(f"Nenhum registro encontrado para a data {data_busca}.")
        return None

    # Separa fixos (índice 8 == 'fixo') e extras (índice 8 == 'extra')
    fixos = [r for r in registros if r[8] == "fixo"]
    extras = [r for r in registros if r[8] == "extra"]

    wb = openpyxl.Workbook()

    # Aba 1: Motoboys Fixos
    aba_fixos = wb.active
    aba_fixos.title = "Motoboys Fixos"
    desenhar_blocos(aba_fixos, fixos)

    # Aba 2: Motoboys Extras
    aba_extras = wb.create_sheet(title="Motoboys Extras")
    desenhar_blocos(aba_extras, extras)

    nome_arquivo = f"Fechamento_{data_busca}.xlsx"
    caminho_completo = os.path.join(obter_pasta_base(), nome_arquivo)
    wb.save(caminho_completo)
    print(f"Planilha gerada com sucesso: {caminho_completo}")
    return caminho_completo


def agrupar_resumo_semanal(registros_fixos, data_inicio, data_fim):
    """
    Agrupa os registros dos motoboys fixos somando entregas, total e KM
    de todo o período selecionado para cada motoboy.
    """
    agrupado = {}
    periodo_texto = f"{data_inicio} a {data_fim}"

    for reg in registros_fixos:
        _, nome, _, taxa, entregas, km_total, _, total, _ = reg
        chave = nome.strip().upper()

        if chave not in agrupado:
            agrupado[chave] = {
                "nome": nome.strip(),
                "taxa": taxa,
                "entregas": 0,
                "km_total": 0.0,
                "total": 0.0
            }

        agrupado[chave]["entregas"] += entregas
        agrupado[chave]["km_total"] += km_total
        agrupado[chave]["total"] += total

    # Converte de volta para o formato de tupla esperado pelo desenhar_blocos
    lista_resumo = []
    for dados in agrupado.values():
        lista_resumo.append((
            0,
            dados["nome"],
            periodo_texto,
            dados["taxa"],
            dados["entregas"],
            dados["km_total"],
            0.0,
            dados["total"],
            "fixo"
        ))

    return lista_resumo


def gerar_relatorio_semanal_fixos(data_inicio, data_fim):
    """
    Gera o arquivo Excel semanal dos motoboys fixos com 2 abas:
    1) Resumo Semanal (somado por motoboy)
    2) Detalhado por Dia (cada dia separado)
    """
    fixos = consultar_semanal_fixos(data_inicio, data_fim)

    if not fixos:
        print(f"Nenhum registro de fixos entre {data_inicio} e {data_fim}.")
        return None

    resumo = agrupar_resumo_semanal(fixos, data_inicio, data_fim)

    wb = openpyxl.Workbook()

    # Aba 1: Resumo somado da semana inteira
    aba_resumo = wb.active
    aba_resumo.title = "Resumo Semanal"
    desenhar_blocos(aba_resumo, resumo)

    # Aba 2: Detalhamento dia a dia
    aba_detalhe = wb.create_sheet(title="Detalhado por Dia")
    desenhar_blocos(aba_detalhe, fixos)

    nome_arquivo = f"Fechamento_Semanal_Fixos_{data_inicio}_a_{data_fim}.xlsx"
    caminho_completo = os.path.join(obter_pasta_base(), nome_arquivo)
    wb.save(caminho_completo)
    print(f"Planilha semanal gerada com sucesso: {caminho_completo}")
    return caminho_completo


def gerar_relatorio_para_impressao(data_busca, tipo):
    """
    Gera um arquivo Excel temporário contendo apenas os motoboys
    do tipo escolhido ('fixo' ou 'extra') para envio direto à impressora.
    """
    registros = buscar_por_data(data_busca)
    filtrados = [r for r in registros if r[8] == tipo]

    if not filtrados:
        print(f"Nenhum registro de '{tipo}' encontrado para a data {data_busca}.")
        return None

    wb = openpyxl.Workbook()
    aba = wb.active
    aba.title = f"Motoboys {tipo.capitalize()}s"
    desenhar_blocos(aba, filtrados)

    # Ajusta para caber na largura de 1 página sem cortar colunas
    aba.page_setup.fitToWidth = 1
    aba.page_setup.fitToHeight = 0
    aba.sheet_properties.pageSetUpPr.fitToPage = True

    nome_arquivo = f"Imprimir_{tipo}_{data_busca}.xlsx"
    caminho_completo = os.path.join(obter_pasta_base(), nome_arquivo)
    wb.save(caminho_completo)
    return caminho_completo


def gerar_relatorio_diario_tipo(data_busca, tipo):
    """Gera a planilha Excel do dia filtrada apenas por 'fixo' ou 'extra'."""
    registros = buscar_por_data(data_busca, tipo)
    if not registros:
        return None

    wb = openpyxl.Workbook()
    aba = wb.active
    aba.title = f"Motoboys {tipo.capitalize()}s"
    desenhar_blocos(aba, registros)

    nome_arquivo = f"Fechamento_{tipo}_{data_busca}.xlsx"
    caminho_completo = os.path.join(obter_pasta_base(), nome_arquivo)
    wb.save(caminho_completo)
    return caminho_completo
