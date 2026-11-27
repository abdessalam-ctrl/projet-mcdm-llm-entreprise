"""
Étape 2 & 3 : Labélisation et Notation des chunks via LLM (Groq).
- Windowed Scoring (3 chunks : précédent, cible, suivant)
- Boucle sur tous les critères détectés
"""

import os
import time
import json
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

# --- CONFIGURATION ---
# --- CHARGEMENT DES VARIABLES D'ENVIRONNEMENT ---
load_dotenv()  # Charge le fichier .env

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError(
        "❌ GROQ_API_KEY manquante.\n"
        "   → Créez un fichier .env à la racine du projet.\n"
        "   → Copiez le contenu de .env.example et ajoutez votre clé."
    )

client = Groq(api_key=GROQ_API_KEY)

INPUT_FILE = Path("/Users/abdessalamabdessalam/Downloads/gem-data/data/processed/chunks_filtres.csv")
OUTPUT_FILE = Path("/Users/abdessalamabdessalam/Downloads/gem-data/data/processed/chunks_scored.csv")

MODEL_NAME = "openai/gpt-oss-20b"
SLEEP_TIME = 1.5
WINDOW_SIZE = 1  # 1 chunk avant + 1 chunk après = fenêtre de 3


def get_window_text(df: pd.DataFrame, current_idx: int) -> tuple:
    """
    Construit la fenêtre de contexte (chunk précédent + cible + suivant).
    Retourne (texte_fenetre, chunk_cible_texte).
    """
    # On s'assure de rester dans les limites du DataFrame
    start = max(0, current_idx - WINDOW_SIZE)
    end = min(len(df), current_idx + WINDOW_SIZE + 1)

    # Récupérer les chunks de la fenêtre
    window_df = df.iloc[start:end]

    # Construire le texte de la fenêtre avec des marqueurs clairs
    window_parts = []
    target_text = ""

    for i, (_, row) in enumerate(window_df.iterrows()):
        # Calculer l'index relatif dans la fenêtre
        relative_pos = start + i

        if relative_pos == current_idx:
            # C'est le chunk cible
            target_text = row["Texte_Avec_Contexte"]
            window_parts.append(
                f"=== CHUNK CIBLE (à évaluer) ===\n{target_text}\n=== FIN CHUNK CIBLE ==="
            )
        else:
            # C'est un chunk de contexte
            window_parts.append(
                f"--- Contexte (ne pas évaluer) ---\n{row['Texte_Avec_Contexte']}\n--- Fin contexte ---"
            )

    window_text = "\n\n".join(window_parts)
    return window_text, target_text


def build_prompt(window_text: str, entreprise: str, critere: str) -> str:
    """
    Construit le prompt pour le LLM avec la fenêtre de contexte.
    """
    return f"""Tu es un analyste ESG expert. Voici plusieurs extraits consécutifs du rapport annuel de l'entreprise {entreprise}.

{window_text}

⚠️ INSTRUCTIONS IMPORTANTES :
- Évalue UNIQUEMENT le "CHUNK CIBLE" (les autres extraits sont là pour te donner du contexte).
- Cet extrait peut être coupé au début ou à la fin (extraction automatique de PDF). Ne pénalise pas l'entreprise pour des informations manquantes à cause de la coupure.

Ta mission pour le critère "{critere}" :
1. Détermine si le CHUNK CIBLE parle VRAIMENT du critère "{critere}".
2. Si oui, donne une note de 1 à 10 évaluant la performance de l'entreprise sur ce critère,
   UNIQUEMENT sur la base du CHUNK CIBLE (1 = très mauvais, 10 = excellent).
3. Si le chunk ne parle pas de ce critère, mets la note à 0.
4. Justifie ta note en UNE phrase courte.

Réponds UNIQUEMENT avec un objet JSON valide, sans texte avant ou après :
{{
    "pertinent": true ou false,
    "score": un entier entre 1 et 10 (ou 0 si non pertinent),
    "justification": "une phrase courte"
}}
"""


def score_chunk(window_text: str, entreprise: str, critere: str) -> dict:
    """
    Envoie la fenêtre au LLM et récupère le score JSON pour le critère donné.
    """
    prompt = build_prompt(window_text, entreprise, critere)

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=500,
            response_format={"type": "json_object"}
        )
        content = response.choices[0].message.content
        return json.loads(content)

    except Exception as e:
        print(f"   ⚠️ Erreur : {e}. Nouvelle tentative dans 5s...")
        time.sleep(5)
        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=500,
                response_format={"type": "json_object"}
            )
            content = response.choices[0].message.content
            return json.loads(content)
        except Exception as e2:
            print(f"   ❌ Échec définitif : {e2}")
            return {"pertinent": False, "score": 0, "justification": f"Erreur API : {e2}"}


def clean_criteria_list(critere_str: str) -> list:
    """
    Nettoie la liste des critères (qui est stockée comme string dans le CSV).
    Ex: "['Environnement', 'Social']" -> ["Environnement", "Social"]
    """
    if pd.isna(critere_str):
        return []
    return critere_str.strip("[]").replace("'", "").split(", ")


def main():
    # 1. Charger les chunks filtrés
    if not INPUT_FILE.exists():
        print(f"❌ Fichier introuvable : {INPUT_FILE}")
        return

    df = pd.read_csv(INPUT_FILE)
    print(f"✅ {len(df)} chunks chargés depuis {INPUT_FILE}\n")

    # 2. Reprise après plantage
    results = []
    processed_keys = set()  # On utilise (Entreprise, Chunk_ID, Critere) comme clé

    if OUTPUT_FILE.exists():
        df_existing = pd.read_csv(OUTPUT_FILE)
        processed_keys = set(zip(
            df_existing["Entreprise"],
            df_existing["Chunk_ID"],
            df_existing["Critere_Evalue"]
        ))
        results = df_existing.to_dict("records")
        print(f"🔄 Reprise : {len(processed_keys)} évaluations déjà faites.\n")

    # 3. Compter le nombre total d'appels à faire
    total_calls = 0
    for _, row in df.iterrows():
        criteres = clean_criteria_list(row["Criteres_Detectes"])
        for critere in criteres:
            if (row["Entreprise"], row["Chunk_ID"], critere) not in processed_keys:
                total_calls += 1
    print(f"🚀 {total_calls} appels LLM à effectuer (1 par critère par chunk)...\n")

    # 4. Boucler sur les chunks
    count = 0
    for idx, row in df.iterrows():
        # Construire la fenêtre de contexte
        window_text, target_text = get_window_text(df, idx)

        # Récupérer TOUS les critères détectés
        criteres = clean_criteria_list(row["Criteres_Detectes"])

        if not criteres:
            continue

        print(f"\n📄 {row['Entreprise']} - Chunk {row['Chunk_ID']} | Critères : {criteres}")

        # BOUCLER SUR CHAQUE CRITÈRE
        for critere in criteres:
            key = (row["Entreprise"], row["Chunk_ID"], critere)

            # Skip si déjà traité
            if key in processed_keys:
                continue

            count += 1
            print(f"   [{count}/{total_calls}] Évaluation critère '{critere}'...")

            # Appel LLM
            result = score_chunk(
                window_text=window_text,
                entreprise=row["Entreprise"],
                critere=critere
            )

            # Ajout au résultat
            results.append({
                "Entreprise": row["Entreprise"],
                "Chunk_ID": row["Chunk_ID"],
                "Critere_Evalue": critere,
                "Pertinent": result.get("pertinent", False),
                "Score": result.get("score", 0),
                "Justification": result.get("justification", ""),
            })

            # Sauvegarde incrémentale toutes les 5 évaluations (sécurité)
            if count % 5 == 0:
                pd.DataFrame(results).to_csv(OUTPUT_FILE, index=False, encoding="utf-8")
                print(f"   💾 Sauvegarde intermédiaire ({len(results)} résultats)")

            time.sleep(SLEEP_TIME)

    # 5. Sauvegarde finale
    df_final = pd.DataFrame(results)
    df_final.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")

    print("\n" + "="*50)
    print(f"✅ TERMINÉ : {len(df_final)} évaluations effectuées")
    print(f"📁 Sauvegardé : {OUTPUT_FILE}")
    print("="*50)

    # 6. Statistiques
    print("\n📊 Statistiques globales :")
    print(f"   - Évaluations pertinentes : {df_final['Pertinent'].sum()}")
    print(f"   - Évaluations non pertinentes : {(~df_final['Pertinent']).sum()}")
    print(f"   - Score moyen global : {df_final['Score'].mean():.2f}")

    print("\n📊 Statistiques par critère :")
    print(df_final.groupby("Critere_Evalue")["Score"].agg(["mean", "count", "std"]))


if __name__ == "__main__":
    main()
