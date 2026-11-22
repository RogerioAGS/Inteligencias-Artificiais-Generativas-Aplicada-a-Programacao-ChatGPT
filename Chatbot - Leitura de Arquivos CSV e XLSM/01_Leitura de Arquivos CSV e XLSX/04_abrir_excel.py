# Abra o terminal do VS Code ou o Prompt de Comando e execute:
# python -m pip install openpyxl
# pip install openpyxl
# executar pelo:
#  ▶ -> Run Current File in Interactive Window

# --------------------------------------------------

from pathlib import Path
from openpyxl import load_workbook

# Caminho do arquivo Excel
caminho_arquivo = Path("dados") / "produtos.xlsx"


def abrir_excel():
    try:
        # Verifica se o arquivo existe
        if not caminho_arquivo.is_file():
            print(f"Arquivo não encontrado: {caminho_arquivo}")
            print("Verifique se a pasta dados está no local correto.")
            return

        # Abre o arquivo Excel
        workbook = load_workbook(
            caminho_arquivo,
            read_only=True,
            data_only=True
        )

        print("Arquivo Excel aberto com sucesso!")

        # Percorre todas as planilhas
        for nome_planilha in workbook.sheetnames:
            planilha = workbook[nome_planilha]

            print(f"\nPlanilha: {nome_planilha}")
            print("-" * 40)

            # Exibe os dados das células
            for linha in planilha.iter_rows(values_only=True):
                if any(valor is not None for valor in linha):
                    print(linha)

        workbook.close()

    except Exception as erro:
        print(f"Erro ao abrir o Excel: {erro}")


if __name__ == "__main__":
    abrir_excel()

