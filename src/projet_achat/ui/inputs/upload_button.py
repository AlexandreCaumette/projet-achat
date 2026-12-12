import json

import streamlit as st
from loguru import logger
from streamlit.typing import UploadedFile

from projet_achat.core.parametres import Parametres


def charger_les_parametres():
    uploaded_file: UploadedFile = st.session_state["fichier_parametres"]

    logger.info(f"Fichier {uploaded_file} chargé")

    if not uploaded_file:
        return

    logger.info(f"Fichier {uploaded_file.name} chargé")

    dict_parametres = json.load(uploaded_file)

    parametres = Parametres.from_dict(dict_parametres)

    st.session_state["parametres"] = parametres

    st.toast(
        f"Le fichier {uploaded_file.name} a bien été chargé", icon=":material/success:"
    )


def main():
    uploaded_file = st.file_uploader(
        label="Importer un fichier de paramètres",
        type="json",
        accept_multiple_files=False,
        on_change=charger_les_parametres,
        key="fichier_parametres",
    )

    logger.info("Fichier chargé...")
