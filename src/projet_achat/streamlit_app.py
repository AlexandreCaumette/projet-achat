from pathlib import Path

import streamlit as st

from projet_achat.layouts import page_accueil, page_parametres, page_resultats
from projet_achat.ui.inputs import download_button


def main():
    icon_path = Path(__file__).parent / "assets" / "logo-icone-64.png"

    st.set_page_config(
        page_title="Projet Achat Immobilier",
        page_icon=icon_path,
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.title(body="Projet Achat Immobilier", icon="🏠")

    if "afficher_resultats" not in st.session_state:
        st.session_state["afficher_resultats"] = False

    pages = {
        "Naviguer dans l'application :": [
            st.Page(
                title="1. Accueil",
                icon="🏠",
                page=page_accueil.main,
                url_path="accueil",
                default=True,
            ),
            st.Page(
                title="2. Paramètres",
                icon="🎛️",
                page=page_parametres.main,
                url_path="parametres",
            ),
            st.Page(
                title="3. Résultats",
                icon="📊",
                page=page_resultats.main,
                url_path="resultats",
                visibility="visible"
                if st.session_state.afficher_resultats
                else "hidden",
            ),
        ]
    }

    current_page = st.navigation(pages=pages)

    with st.sidebar:
        logo_path = Path(__file__).parent / "assets" / "logo-complet.svg"

        st.logo(image=logo_path, size=100)

        st.text(
            "Vous voulez enregistrer vos paramètres pour les réutiliser plus tard ?"
        )

        if "parametres" in st.session_state:
            download_button.main()

        else:
            st.warning(
                "Il faut d'abord renseigner des paramètres avant de pouvoir les télécharger.",
                icon=":material/warning:",
            )

        st.divider()

        st.text("Vous avez déjà un fichier de paramètres ?")

        st.file_uploader(label="Importer un fichier de paramètres", type=["json"])

    current_page.run()


if __name__ == "__main__":
    main()
