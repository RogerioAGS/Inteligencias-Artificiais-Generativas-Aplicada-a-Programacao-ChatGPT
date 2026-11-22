
# Alternativa Melhor para PDFs complexos

#python
import pdfplumber

with pdfplumber.open("./contrato.pdf") as pdf:
    for pagina in pdf.pages:
        print(pagina.extract_text())
