import datetime as dt
import json
from dataclasses import asdict

import streamlit as st


def main():
    st.download_button(
        label="Télécharger les paramètres",
        icon=":material/download:",
        type="primary",
        data=json.dumps(
            asdict(st.session_state.parametres), indent=2, ensure_ascii=False
        ),
        file_name=f"{dt.datetime.now().strftime('%Y-%m-%dT%H-%M-%S')}_parametres_projet_achat.json",
    )
