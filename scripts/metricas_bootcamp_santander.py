from decimal import Decimal
import pandas as pd
#
#df = pd.read_csv('/home/felip/Documentos/pipeline_dados/data_processed/sales_clean.csv', sep=';', decimal=',')

class Metricas:

    def __init__(self, df):
        self.df = df

    def pedidos_concluidos(self) -> pd.DataFrame:
        return self.df[self.df["status"] == "concluido"].copy()

    def receita_total(self) -> Decimal:
        validos = self.pedidos_concluidos()
        return Decimal(str(validos['receita'].sum()))


    def total_pedidos_concluidos(self) -> int:
        return self.pedidos_concluidos()['pedido_id'].nunique()

    def produtos_vendidos(self) -> int:
        return int(self.pedidos_concluidos()['quantidade'].sum())

    def clientes_unicos(self) -> int:
        return self.pedidos_concluidos()['cliente_id'].nunique()

    def valor_medio_ticket(self) -> Decimal:
        pedidos = self.total_pedidos_concluidos()
        if pedidos == 0:
            return Decimal(0)
        return self.receita_total() / pedidos

    def taxa_cancelamento(self) -> float:
        total = self.df['pedido_id'].nunique()
        cancelado = self.df.loc[self.df["status"] == 'cancelado', 'pedido_id'].nunique()
        return (cancelado / total * 100) if total else 0.0

    def renda_mensal(self) -> pd.DataFrame:
        validos = self.pedidos_concluidos()
        return validos.groupby('mes', as_index=False)[['receita']].sum().sort_values(by='mes')
    
    def receita_media_por_cliente(self) -> Decimal:
        clientes = self.clientes_unicos()
        if clientes == 0:
            return Decimal(0)
        return self.receita_total() / clientes

#metricas = Metricas(df)

#print(metricas.clientes_unicos())