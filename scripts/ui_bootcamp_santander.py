import pandas as pd
import plotly.express as px
import streamlit as st
from metricas_bootcamp_santander import Metricas
from llm import ask_openrouter

#df = pd.read_csv('/home/felip/Documentos/pipeline_dados/data_processed/sales_clean.csv', sep=';', decimal=',')
@st.cache_data
def load_data():
    return pd.read_csv('/home/felip/Documentos/pipeline_dados/data_processed/sales_clean.csv', sep=';', decimal=',')

def dashboard():
    df = load_data()
    st.set_page_config(
        page_title='DataPilot',
        page_icon=':material/analytics:',
        layout='wide')

    with st.sidebar:
        st.subheader(':material/tune: Controle')
        st.caption("Filtre a visualização")
        categorias = st.pills(
            "Categorias",
            sorted(df["categoria"].unique()),
            selection_mode='multi',
            width="stretch",
            key="Categorias",
        )
    filtered_df = df[df['categoria'].isin(categorias)] if categorias else df
    metricas = Metricas(filtered_df)
    data = metricas.renda_mensal()

    with st.container(horizontal=True, horizontal_alignment='distribute', vertical_alignment='center'):
        st.title(":material/space_dashboard: :violet[DataPilot]", anchor=False)
        st.caption("Visão consolidada das vendas por categoria e período.")
        st.badge("Painel de vendas", icon=":material/space_dashboard:", color="violet")

    st.space("small")

    revenue_panel, secondary_panel = st.columns([1.65, 1])
    revenue_panel.metric(
        ":violet-badge[:material/paid: Receita total]",
        f"R$ {metricas.receita_total(): ,.2f}",
        border=True,
        height=280,
        chart_data=data["receita"],
        chart_type="area",
        delta_color='violet',
    )
    with secondary_panel:
        st.metric(
            ":blue-badge[:material/receipt_long: pedidos]",
            metricas.total_pedidos_concluidos(),
            border=True,
            height=132,
        )
        st.metric(
            ":green-badge[:material/analytics: Ticket médio]",
            f"R$ {metricas.valor_medio_ticket(): ,.2f}",
            border=True,
            height=132,
        )
        st.metric(
            ":orange-badge[:material/person: Receita por cliente]",
            f"R$ {metricas.receita_media_por_cliente():,.2f}",
            border=True,
            height=132,
        )

    st.space("small")

    fig = px.line(data, x='mes', y='receita', markers=True)
    fig.update_traces(
        line={"color": "#cba6f7", "width":3},
        marker={"color": "#b4befe", "size": 7},
        fill='tozeroy',
        fillcolor="rgba(203, 166, 247, 0.08)",
    )
    fig.update_layout(
        height=380,
        margin={"l": 20, "t":20, "b":18},
        hovermode="x unified",
        xaxis_title=None,
        yaxis_title=None,
    )
    fig.update_yaxes(tickprefix="R$ ", tickformat="~s")

    with st.container(border=True):
            with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
                 st.subheader(":material/show_chart: Receita por mês")
                 st.badge("Mensal", color="blue")
            st.plotly_chart(
                 fig,
                 width="stretch",
                 config={"displayModeBar": False, "scrollZoom": False},
            )

def data_chat():
    st.markdown(
        """
        <style>
        [data-testid="stChatMessage"] p {font-size: 1.15rem; line-height: 1.7; }
        [data-testid='stChatInput] textaren {font-size: 1.1rem; }
        </style>
        """,
        unsafe_allow_html=True
    )
    df = load_data()
    st.title(":material/forum: :violet[Converse com os dados]", anchor=False)
    st.caption("Pergunte sobre os indicadores calculados na painel.")

    messages = st.session_state.setdefault("data_chat_messages", [])
    for message in messages:
            with st.chat_message(message["role"], avatar=message.get("avatar")):
                 st.write(message["content"])

    if question := st.chat_input("Faça uma pergunta sobre os dados", submit_mode='disable'):
        messages.append({"role":"user", "content": question})
        with st.chat_message("user"):
             st.write(question)

        with st.chat_message("assistant", avatar=":material/robot_2:"):
            with st.spinner("Consultando os dados..."):
                answer = ask_openrouter(question, df)
                st.write(answer)
        messages.append({"role": "assistant", "content": answer, "avatar": ":material/robot_2:"})