# ------------------------------------------------

# Abra o terminal do VS Code ou o Prompt de Comando e execute:
# python -m pip install PyPDF2
# executar pelo
# Run Current File in Interactive Window


from pathlib import Path
from PyPDF2 import PdfReader

# # ==========================================
# # CONFIGURAÇÃO DO ARQUIVO PDF
# # ==========================================

caminho_pdf = Path("dados/contrato.pdf")

# ==========================================
# LEITURA DO ARQUIVO
# ==========================================

def extrair_texto_pdf(caminho):
    """Extrai o texto de todas as páginas de um PDF."""

    if not caminho.exists():
        print(f"ERRO: Arquivo não encontrado: {caminho}")
        print("Verifique se o PDF está na pasta correta.")
        return

    try:
        leitor = PdfReader(str(caminho))

        texto_paginas = []

        for numero, pagina in enumerate(leitor.pages, start=1):
            texto = pagina.extract_text()

            if texto:
                texto_paginas.append(texto)
            else:
                print(f"Aviso: Nenhum texto extraído da página {numero}.")

        texto_completo = "\n".join(texto_paginas)

        if texto_completo.strip():
            print("\n===== TEXTO EXTRAÍDO DO PDF =====\n")
            print(texto_completo)
        else:
            print("Nenhum texto foi extraído do PDF.")
            print("O documento pode ser digitalizado como imagem.")

    except Exception as erro:
        print(f"Erro ao ler o PDF: {erro}")


# ==========================================
# EXECUÇÃO DO PROGRAMA
# ==========================================

if __name__ == "__main__":
    extrair_texto_pdf(caminho_pdf)


