
from pathlib import Path
from tkinter import Tk, filedialog
from openpyxl import load_workbook


def selecionar_excel():
    """Abre uma janela para selecionar um arquivo Excel."""

    janela = Tk()
    janela.withdraw()

    caminho = filedialog.askopenfilename(
        title="Selecione um arquivo Excel",
        filetypes=[
            ("Arquivos Excel", "*.xlsx"),
            ("Todos os arquivos", "*.*")
        ]
    )

    janela.destroy()
    return caminho


def ler_excel(caminho):
    """Lê e apresenta os dados de todas as planilhas."""

    try:
        # Abre o arquivo Excel.
        planilha = load_workbook(
            caminho,
            read_only=True,
            data_only=True
        )

        print("\n===== CONTEÚDO DO ARQUIVO EXCEL =====")

        # Percorre todas as abas do arquivo.
        for nome_aba in planilha.sheetnames:
            aba = planilha[nome_aba]

            print(f"\n--- Planilha: {nome_aba} ---")

            encontrou_dados = False

            for linha in aba.iter_rows(values_only=True):
                if any(valor is not None for valor in linha):
                    print(linha)
                    encontrou_dados = True

            if not encontrou_dados:
                print("Esta planilha está vazia.")

        planilha.close()

    except Exception as erro:
        print(f"Erro ao abrir o arquivo Excel: {erro}")


def main():
    print("=== LEITOR DE ARQUIVOS EXCEL ===")

    caminho = selecionar_excel()

    if not caminho:
        print("Nenhum arquivo foi selecionado.")
        return

    print(f"\nArquivo selecionado: {caminho}")
    ler_excel(caminho)


if __name__ == "__main__":
    main()

