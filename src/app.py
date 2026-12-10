import httpx
import streamlit as st

st.title("NutriScope")

code_barres = st.text_input("Saisis un code-barres")

if st.button("Rechercher"):
    if not code_barres.strip():
        st.warning("Saisis un code-barres avant de lancer la recherche.")
    else:
        url = f"http://127.0.0.1:8000/produits/{code_barres.strip()}/score"

        try:
            response = httpx.get(url, timeout=30)
            response.raise_for_status()
            score = response.json()

            st.write("Score prédit :", score["predicted_grade"].upper())
            st.write("Confiance :", f"{score['confidence']:.0%}")
            st.write(
                "Score enregistré dans la base :",
                score["nutriscore_grade"] or "Non renseigné",
            )

        except httpx.HTTPStatusError as erreur:
            st.error(f"L’API a répondu avec le code HTTP {erreur.response.status_code}.")
        except httpx.RequestError:
            st.error("Impossible de joindre l’API. Vérifie qu’elle tourne sur le port 8000.")
