import streamlit as st

from projet_achat.layouts import page_parametres, page_resultats


def main():
    st.set_page_config(
        page_title="Projet Achat Immobilier",
        page_icon=r"src\projet_achat\assets\logo-icone-64.png",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.title("Projet Achat Immobilier")

    with st.sidebar:
        st.logo(image=r"src\projet_achat\assets\logo-complet.svg", size="large")

        st.html("""
        <style>
        /* Cible l'image du logo dans l'en-tête / barre latérale */
        img.stLogo {
            margin-top: 60px !important; /* Ajustez cette valeur selon vos besoins */
            height: 96px !important;
            max-height: 96px !important;
            width: auto !important;
            max-width: 100% !important;
        }
        </style>
        """)

        st.space()

        page_parametres.main()

    page_resultats.main()


if __name__ == "__main__":
    main()
