"""
Application Streamlit PRO - Pipeline MCDM-LLM interactif.
Permet de lancer chaque étape du pipeline et de suivre l'avancement en temps réel.
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import time
import sys
import io
from pathlib import Path
import base64

# --- CONFIGURATION DE LA PAGE ---
st.set_page_config(
    page_title="Pipeline MCDM-LLM",
    page_icon="🛢️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CHEMINS ---
# --- DÉTECTION ROBUSTE DE LA RACINE DU PROJET ---
def find_project_root():
    """Remonte les dossiers jusqu'à trouver celui qui contient 'src/' et 'data/'."""
    current = Path(__file__).resolve().parent
    for _ in range(5):  # Remonter max 5 niveaux
        if (current / "src").exists() and (current / "data").exists():
            return current
        current = current.parent
    # Fallback : racine du dépôt (pour Streamlit Cloud)
    return Path(__file__).resolve().parent.parent

BASE_DIR = find_project_root()
DATA_DIR = BASE_DIR / "data"
PROCESSED_DIR = DATA_DIR / "processed"
RAW_DIR = DATA_DIR / "raw"
BACKGROUND_IMAGE = BASE_DIR / "app" / "background.jpg"


# ============================================================
# FONCTION POUR CHARGER L'IMAGE DE FOND
# ============================================================
def get_base64_image(image_path):
    """Encode une image en base64 pour l'utiliser en CSS."""
    if not image_path.exists():
        return None
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode()


def set_background(image_path):
    """Applique une image de fond à l'application."""
    img_base64 = get_base64_image(image_path)
    if img_base64:
        st.markdown(
            f"""
            <style>
            /* ===== IMAGE DE FOND SUR TOUTE LA PAGE ===== */
            .stApp {{
                background-image: url("data:image/jpeg;base64,{img_base64}");
                background-size: cover;
                background-position: center;
                background-repeat: no-repeat;
                background-attachment: fixed;
            }}

            /* ===== SUPPRIMER LE VOILE BLANC GLOBAL ===== */
            .stApp::before {{
                content: none !important;
                background-color: transparent !important;
            }}

            /* ===== ZONE CENTRALE TRANSPARENTE ===== */
            .main .block-container {{
                background-color: rgba(0, 0, 0, 0.0) !important;
                border-radius: 15px;
                padding: 2rem;
                box-shadow: none !important;
            }}

            /* ===== TEXTE LISIBLE SUR L'IMAGE (ombre portée) ===== */
            .main .block-container h1,
            .main .block-container h2,
            .main .block-container h3,
            .main .block-container p,
            .main .block-container label,
            .main .block-container .stMarkdown {{
                color: #FFFFFF !important;
                text-shadow: 2px 2px 6px rgba(0, 0, 0, 0.9),
                             0px 0px 10px rgba(0, 0, 0, 0.7);
            }}

            /* ===== ONGLETS ===== */
            .stTabs [data-baseweb="tab-list"] {{
                background-color: rgba(0, 0, 0, 0.4);
                border-radius: 8px;
                padding: 5px;
            }}

            .stTabs [data-baseweb="tab"] {{
                color: #FFFFFF !important;
                font-weight: bold;
                text-shadow: 1px 1px 3px rgba(0, 0, 0, 0.9);
            }}

            .stTabs [aria-selected="true"] {{
                background-color: rgba(46, 134, 171, 0.8) !important;
                border-radius: 6px;
            }}

            /* ===== SIDEBAR (inchangée - bleu foncé opaque) ===== */
            [data-testid="stSidebar"] {{
                background-color: rgba(30, 58, 95, 0.98) !important;
            }}

            [data-testid="stSidebar"] * {{
                color: white !important;
                text-shadow: none !important;
            }}

            /* ===== BOUTONS ===== */
            .stButton > button {{
                background-color: #2E86AB;
                color: white;
                border-radius: 8px;
                border: none;
                padding: 0.6rem 1.2rem;
                font-weight: bold;
                transition: all 0.3s;
                text-shadow: none !important;
            }}

            .stButton > button:hover {{
                background-color: #1E3A5F;
                transform: scale(1.02);
            }}

            /* ===== ZONE DE LOGS (terminal) ===== */
            .log-terminal {{
                background-color: #1E1E1E;
                color: #00FF00;
                font-family: 'Courier New', monospace;
                padding: 1rem;
                border-radius: 8px;
                height: 400px;
                overflow-y: auto;
                font-size: 0.85rem;
            }}

            /* ===== DATAFRAMES ET TABLEAUX ===== */
            .stDataFrame {{
                background-color: rgba(255, 255, 255, 0.95) !important;
                border-radius: 8px;
                padding: 5px;
            }}

            /* ===== ALERTES (success, warning, error) ===== */
            .stAlert {{
                background-color: rgba(255, 255, 255, 0.95) !important;
                border-radius: 8px;
            }}

            /* ===== WIDGETS DE LA ZONE CENTRALE ===== */
            .main .block-container .stSelectbox,
            .main .block-container .stMultiSelect,
            .main .block-container .stSlider {{
                background-color: rgba(255, 255, 255, 0.9);
                border-radius: 8px;
                padding: 5px;
            }}
            </style>
            """,
            unsafe_allow_html=True
        )


# ============================================================
# CLASSE POUR CAPTURER LES LOGS EN TEMPS RÉEL
# ============================================================
class StreamlitLogger:
    """Redirige les prints vers un conteneur Streamlit."""

    def __init__(self, container):
        self.container = container
        self.logs = []

    def write(self, message):
        if message.strip():
            self.logs.append(message.strip())
            # Garder seulement les 100 dernières lignes
            if len(self.logs) > 100:
                self.logs = self.logs[-100:]
            self.container.code("\n".join(self.logs), language="bash")

    def flush(self):
        pass


# ============================================================
# FONCTIONS D'EXÉCUTION DU PIPELINE
# ============================================================
def run_script(script_path, description, log_container, progress_bar):
    """
    Exécute un script Python en capturant sa sortie en temps réel.
    """
    if not script_path.exists():
        st.error(f"❌ Script introuvable : {script_path}")
        return False

    log_container.info(f"🚀 Démarrage : {description}")
    progress_bar.progress(10, text=f"Exécution de {script_path.name}...")

    try:
        # Rediriger stdout vers le logger Streamlit
        old_stdout = sys.stdout
        sys.stdout = StreamlitLogger(log_container)

        # Importer et exécuter le script
        import importlib.util
        spec = importlib.util.spec_from_file_location("module", script_path)
        module = importlib.util.module_from_spec(spec)

        # ⭐ EXÉCUTER LE MODULE
        spec.loader.exec_module(module)

        # ⭐ APPELER main() EXPLICITEMENT
        if hasattr(module, "main"):
            module.main()
        else:
            log_container.warning(f"⚠️ {script_path.name} n'a pas de fonction main()")

        # Restaurer stdout
        sys.stdout = old_stdout

        progress_bar.progress(100, text=f"✅ {description} terminé !")
        return True

    except Exception as e:
        sys.stdout = old_stdout
        log_container.error(f"❌ Erreur : {str(e)}")
        import traceback
        log_container.code(traceback.format_exc(), language="python")
        return False

def run_pipeline_step(step_name, script_name, log_container, progress_bar):
    """Lance une étape spécifique du pipeline."""
    script_path = BASE_DIR / "src" / script_name
    return run_script(script_path, step_name, log_container, progress_bar)


# ============================================================
# APPLICATION PRINCIPALE
# ============================================================
def main():
    # Appliquer l'image de fond
    set_background(BACKGROUND_IMAGE)

    # --- HEADER ---
    col1, col2 = st.columns([3, 1])
    with col1:
        st.title("🛢️ Pipeline MCDM-LLM")
        st.markdown("**Évaluation multicritère des entreprises pétrolières**")
        st.markdown("*Combinaison de données financières et de scores ESG extraits par IA*")


    st.markdown("---")

    # --- SIDEBAR : CONTRÔLE DU PIPELINE ---
    st.sidebar.title("🎛️ Contrôle du Pipeline")
    st.sidebar.markdown("Lancez chaque étape dans l'ordre.")

    # État des étapes
    steps = {
        "1. Extraction PDF": "pdf_extraction.py",
        "2. Filtrage": "filtering.py",
        "3. Scoring LLM": "llm_scoring.py",
        "4. Agrégation": "aggregation.py",
        "5. Prétraitement financier": "financial_preprocessing.py",
        "6. Fusion": "merge_data.py",
        "7. TOPSIS": "topsis_mcdm.py",
        "8. Sensibilité": "sensitivity_analysis.py",
    }

    # --- SIDEBAR : ÉTAT DES FICHIERS AVEC TÉLÉCHARGEMENT ---
    st.sidebar.subheader("📊 État des fichiers")

    # Bouton pour rafraîchir manuellement
    if st.sidebar.button("🔄 Rafraîchir l'état"):
        st.rerun()

    files_status = {
        "chunks_bruts.csv": PROCESSED_DIR / "chunks_bruts.csv",
        "chunks_filtres.csv": PROCESSED_DIR / "chunks_filtres.csv",
        "chunks_scored.csv": PROCESSED_DIR / "chunks_scored.csv",
        "scores_agreges.csv": PROCESSED_DIR / "scores_agreges.csv",
        "financial_normalized.csv": PROCESSED_DIR / "financial_normalized.csv",
        "matrice_mcdm_finale.csv": PROCESSED_DIR / "matrice_mcdm_finale.csv",
        "topsis_resultats.csv": PROCESSED_DIR / "topsis_resultats.csv",
        "topsis_sensibilite.csv": PROCESSED_DIR / "topsis_sensibilite.csv",
    }

    for name, path in files_status.items():
        if path.exists():
            size = path.stat().st_size / 1024
            # Créer 2 colonnes : une pour le statut, une pour le bouton
            col_status, col_download = st.sidebar.columns([3, 1])

            with col_status:
                st.success(f"✅ {name} ({size:.1f} Ko)")

            with col_download:
                # Lire le fichier en binaire pour le téléchargement
                with open(path, "rb") as f:
                    st.download_button(
                        label="⬇️",
                        data=f,
                        file_name=name,
                        mime="text/csv",
                        key=f"download_{name}",
                        help=f"Télécharger {name}"
                    )
        else:
            st.sidebar.warning(f"⏳ {name} (manquant)")

    st.sidebar.markdown("---")
    st.sidebar.subheader("🚀 Lancer une étape")

    # Boutons pour chaque étape
    selected_step = st.sidebar.selectbox(
        "Choisir une étape",
        list(steps.keys())
    )

    if st.sidebar.button(f"▶️ Lancer {selected_step}"):
        st.session_state["run_step"] = selected_step

    # Bouton pour tout lancer
    if st.sidebar.button("🚀 Lancer TOUT le pipeline"):
        st.session_state["run_all"] = True

    st.sidebar.markdown("---")
    st.sidebar.markdown("**ℹ️ Info**")
    st.sidebar.info(
        "Les logs s'affichent en temps réel dans la zone principale. "
        "Le scoring LLM peut prendre plusieurs minutes."
    )

    # --- ZONE PRINCIPALE : LOGS ET VISUALISATION ---

    # Onglets
    tab1, tab2, tab3 = st.tabs(["📺 Logs en temps réel", "📊 Résultats", "ℹ️ À propos"])

    with tab1:
        st.subheader("📺 Console d'exécution")
        st.markdown("Suivez l'avancement du pipeline en temps réel.")

        # Conteneur pour les logs
        log_container = st.empty()
        log_container.code("En attente de lancement...", language="bash")

        # Barre de progression
        progress_bar = st.progress(0, text="Prêt à démarrer")

        # Exécution si demandée
        if "run_step" in st.session_state:
            step = st.session_state["run_step"]
            script = steps[step]
            log_container.info(f"🚀 Lancement de : {step}")
            run_pipeline_step(step, script, log_container, progress_bar)
            del st.session_state["run_step"]

        if "run_all" in st.session_state:
            st.info("🚀 Lancement du pipeline complet...")
            for i, (step, script) in enumerate(steps.items(), 1):
                progress_bar.progress(i / len(steps), text=f"Étape {i}/{len(steps)} : {step}")
                success = run_pipeline_step(step, script, log_container, progress_bar)
                if not success:
                    st.error(f"❌ Le pipeline s'est arrêté à l'étape : {step}")
                    break
                time.sleep(1)
            else:
                st.success("✅ Pipeline complet terminé avec succès !")
            del st.session_state["run_all"]

    with tab2:
        st.subheader("📊 Résultats du TOPSIS")

        results_file = PROCESSED_DIR / "topsis_resultats.csv"
        if results_file.exists():
            results = pd.read_csv(results_file)

            col1, col2, col3 = st.columns(3)
            best = results.iloc[0]
            worst = results.iloc[-1]

            col1.metric("🏆 Meilleure entreprise", best["Entreprise"], f"CC = {best['CC']:.4f}")
            col2.metric("📉 Dernière entreprise", worst["Entreprise"], f"CC = {worst['CC']:.4f}")
            col3.metric("📊 Écart", f"{(best['CC'] - worst['CC']):.4f}")

            st.markdown("---")

            # Tableau
            display_df = results[["Rang", "Entreprise", "CC"]].copy()
            display_df["CC"] = display_df["CC"].round(4)
            st.dataframe(display_df, use_container_width=True, hide_index=True)

            # Graphique
            fig, ax = plt.subplots(figsize=(10, 5))
            colors = sns.color_palette("viridis", len(results))
            bars = ax.bar(results["Entreprise"], results["CC"], color=colors, edgecolor="black")
            for bar, val in zip(bars, results["CC"]):
                ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01,
                        f"{val:.3f}", ha="center", va="bottom", fontweight="bold")
            ax.set_title("Scores TOPSIS", fontsize=14, fontweight="bold")
            ax.set_ylabel("Coefficient de Proximité (CC)")
            ax.set_ylim(0, 1.1)
            ax.grid(axis="y", alpha=0.3)
            st.pyplot(fig)
            plt.close()
        else:
            st.warning("⚠️ Aucun résultat. Lance d'abord l'étape 7 (TOPSIS).")

    with tab3:
        st.subheader("ℹ️ À propos")
        st.markdown("""
        ### 🎯 Objectif
        Évaluer la performance de 4 majors pétrolières (Shell, Eni, TotalEnergies, Saudi Aramco)
        en combinant données financières (data structurée) et scores ESG extraits par LLM (data non structurée).

        ### 🔬 Pipeline
        1. **Extraction** : PDFs → chunks sémantiques
        2. **Filtrage** : Sélection par mots-clés ESG
        3. **Scoring LLM** : Notes sur 10 par critère
        4. **Agrégation** : Moyenne par entreprise
        5. **Fusion** : Financier + ESG
        6. **TOPSIS** : Classement multicritère
        7. **Sensibilité** : Test de 4 scénarios

        ### 🛠️ Technologies
        Python, Pandas, Groq API, TOPSIS, Streamlit
        """)


if __name__ == "__main__":
    main()
