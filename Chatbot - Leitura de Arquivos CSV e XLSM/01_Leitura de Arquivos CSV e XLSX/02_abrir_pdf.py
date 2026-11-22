# No terminal do VS Code, execute:
# python -m pip install pypdf
# Como executar no VS Code
# 1 - Abra abrir_pdf.py e clique em ▶ Run Python File.
# 2- Selecionar o PDF
#  Uma janela será aberta. Localize seu documento, 
#  selecione-o e clique em Abrir.
# 3 - Conferir o resultado
#  O texto extraído aparecerá no terminal, e uma cópia será 
#  salva automaticamente em um arquivo .txt na mesma pasta do PDF.

# ---------------------------------------------------------------------------------

from pathlib import Path
from tkinter import Tk, filedialog
from pypdf import PdfReader


def selecionar_pdf():
    """Abre uma janela para selecionar um arquivo PDF."""

    janela = Tk()
    janela.withdraw()

    caminho = filedialog.askopenfilename(
        title="Selecione um arquivo PDF",
        filetypes=[("Arquivos PDF", "*.pdf")]
    )

    janela.destroy()
    return caminho


def ler_pdf(caminho_pdf):
    """Lê e extrai o texto de um arquivo PDF."""

    try:
        leitor = PdfReader(caminho_pdf)

        if leitor.is_encrypted:
            print("O PDF está protegido por senha.")
            return

        textos = []

        for numero, pagina in enumerate(leitor.pages, start=1):
            texto = pagina.extract_text()

            if texto:
                textos.append(
                    f"\n--- Página {numero} ---\n{texto}"
                )
            else:
                textos.append(
                    f"\n--- Página {numero}: sem texto extraível ---"
                )

        texto_completo = "\n".join(textos)

        print("\n===== CONTEÚDO DO PDF =====")
        print(texto_completo)

        # Salva o texto extraído em um arquivo TXT.
        arquivo_saida = Path(caminho_pdf).with_suffix(".txt")
        arquivo_saida.write_text(
            texto_completo,
            encoding="utf-8"
        )

        print(f"\nTexto salvo em: {arquivo_saida}")

    except Exception as erro:
        print(f"Não foi possível ler o PDF: {erro}")


def main():
    print("=== LEITOR DE ARQUIVOS PDF ===")
    print("Selecione o arquivo PDF na janela que será aberta.")

    caminho = selecionar_pdf()

    if not caminho:
        print("Nenhum arquivo foi selecionado.")
        return

    print(f"\nArquivo selecionado: {caminho}")
    ler_pdf(caminho)


if __name__ == "__main__":
    main()
