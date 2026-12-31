import os
import pandas as pd

df = pd.read_csv('/home/felip/Documentos/pipeline_dados/data_raw/sales.csv')

#print(df.head(0))
#print(df.shape)
#print(df.dtypes)
#print(df.isna().sum())

df['data'] = pd.to_datetime(df['data'], errors='coerce')

df['mes'] = df['data'].dt.to_period('M').astype(str)

df['status'] = df['status'].str.strip().str.lower()

df = df.drop_duplicates()

df['receita'] = df['quantidade'] * df['preco_unitario']

df.to_csv('pipeline_dados/data_processed/sales_clean.csv', index=False, decimal=',', sep=';')
print('Arquivo sales_clean criado com sucesso')