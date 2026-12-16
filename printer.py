import os
import sys
import time
import subprocess
from reports import gerar_relatorio_para_impressao


def imprimir_folha(data_busca, tipo):
    """
    Imprime na impressora padrão apenas a folha escolhida ('fixo' ou 'extra').
    Funciona tanto no Linux (desenvolvimento) quanto no Windows (caixa).
    """
    if tipo not in ("fixo", "extra"):
        print("Tipo inválido! Escolha 'fixo' ou 'extra'.")
        return False

    caminho_arquivo = gerar_relatorio_para_impressao(data_busca, tipo)

    if not caminho_arquivo or not os.path.exists(caminho_arquivo):
        return False

    caminho_absoluto = os.path.abspath(caminho_arquivo)

    # Verifica o sistema operacional antes de disparar a impressão
    if sys.platform.startswith("win"):
        # Comando nativo do Windows
        os.startfile(caminho_absoluto, "print")
        print(f"[Windows] Enviado para impressão ({tipo.upper()}): {caminho_arquivo}")
        time.sleep(2)
    else:
        # No Linux, envia para o gerenciador de impressão padrão (CUPS) via LibreOffice
        try:
            subprocess.run(["libreoffice", "--headless", "-p", caminho_absoluto], check=True)
            print(f"[Linux] Enviado para fila de impressão ({tipo.upper()}): {caminho_arquivo}")
        except FileNotFoundError:
            # Caso o LibreOffice não esteja instalado, apenas avisa e abre o arquivo na tela
            print(f"[Simulação] Planilha pronta para impressão em: {caminho_absoluto}")
            subprocess.run(["xdg-open", caminho_absoluto])

    return True