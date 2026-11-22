

# ----------------------------
#**Leitura de XLSX**

# python

import pandas as pd

planilha = pd.read_excel("produtoss.xlsx")

print(planilha.head())

# # ----------------------------

# id=1
# filtro = dados[dados["preco"] > 100]

# print(filtro)


# ---------------------

# import pandas as pd

# planilha = pd.read_excel("dados/produtoss.xlsx")

# # Visualizar as primeiras linhas
# print(planilha.head())

# # Total de linhas e colunas
# linhas, colunas = planilha.shape

# print("Total de linhas:", linhas)
# print("Total de colunas:", colunas)