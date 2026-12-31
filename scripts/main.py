
from ui_bootcamp_santander import dashboard, data_chat
import streamlit as st

st.set_page_config(
    page_title="DataPilot",
    page_icon=":material/analytics:",
    layout="wide",
)

page = st.navigation(
    [
        st.Page(dashboard, title="Painel", icon=":material/space_dashboard:", default=True),
        st.Page(data_chat, title="Converso com os dados", icon=":material/forum:"),
    ],
    position="sidebar"
)
page.run()