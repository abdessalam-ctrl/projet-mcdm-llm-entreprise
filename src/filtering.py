"""
Filtrage AGRESSIF v2 - Objectif : 200-250 chunks sans perte d'information.
"""

import pandas as pd
import re
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# --- CONFIGURATION ---
INPUT_FILE = Path("/Users/abdessalamabdessalam/Downloads/gem-data/data/processed/chunks_bruts.csv")  # Adapte le nom
OUTPUT_FILE = Path("/Users/abdessalamabdessalam/Downloads/gem-data/data/processed/chunks_filtres.csv")

# Nombre minimum de mots-clés distincts pour garder un chunk
MIN_KEYWORDS_MATCHED = 3

# Seuil de déduplication (plus bas = plus agressif)
DEDUP_THRESHOLD = 0.75

# Nombre maximum de chunks par entreprise
MAX_CHUNKS_PER_COMPANY = 10

# --- TON DICTIONNAIRE (conservé tel quel) ---
KEYWORDS_STRICTS = {
    "Environnement": [
        r"carbon", r"emission", r"scope [1-3]", r"ghg", r"greenhouse gas",
        r"net.?zero", r"decarboni", r"climate change", r"global warming",
        r"methane", r"flaring", r"energy transition", r"just transition",
        r"renewable", r"solar", r"wind", r"hydrogen", r"biofuel",
        r"biodiversit", r"water", r"ecosystem", r"circular economy",
        r"pollution", r"waste", r"spill", r"environmental impact"
    ],
    "Social": [
        r"health", r"safety", r"accident", r"injur", r"fatality",
        r"workplace safety", r"occupational", r"hse", r"process safety",
        r"human right", r"community", r"indigenous", r"local content",
        r"stakeholder", r"social impact", r"philanthrop", r"charity",
        r"employee", r"workforce", r"diversity", r"inclusion", r"gender",
        r"training", r"upskilling", r"labor", r"human capital", r"talent"
    ],
    "Gouvernance": [
        r"board of directors", r"board", r"committee", r"governance",
        r"corporate governance", r"director", r"chairman", r"ceo",
        r"ethic", r"code of conduct", r"codice etico", r"compliance",
        r"anti.?corruption", r"bribery", r"fraud", r"hotline", r"whistleblower",
        r"conflict of interest", r"transparen", r"tax strategy",
        r"risk management", r"internal control", r"audit", r"shareholder",
        r"remuneration", r"compensation", r"succession", r"cybersecurity"
    ]
}


def basic_filter(df):
    """Filtre basique : longueur et ratio alphabétique."""
    print(f"📥 Initial : {len(df)} chunks")

    # Au moins 100 mots
    df = df[df["Texte_Brut"].apply(lambda x: len(str(x).split()) >= 100)]
    print(f"   Après filtre longueur (>=100 mots) : {len(df)}")

    # Au moins 60% de lettres
    def ratio_lettres(texte):
        return sum(c.isalpha() for c in texte) / len(texte) if texte else 0
    df = df[df["Texte_Brut"].apply(ratio_lettres) >= 0.6]
    print(f"   Après filtre alphabétique (>=60%) : {len(df)}")

    # Pas de longues séquences de chiffres (tableaux)
    def has_long_number_sequence(texte):
        return bool(re.search(r'\d{5,}', texte))
    df = df[~df["Texte_Brut"].apply(has_long_number_sequence)]
    print(f"   Après filtre anti-tableaux : {len(df)}")

    return df.reset_index(drop=True)


def keyword_density_filter(df):
    """
    NOUVEAU FILTRE : Garde uniquement les chunks avec AU MOINS 3 mots-clés DISTINCTS.
    Un chunk qui parle vraiment d'un sujet mentionnera plusieurs termes liés.
    """
    print(f"\n🔍 Filtre de densité (>= {MIN_KEYWORDS_MATCHED} mots-clés distincts)...")

    def count_distinct_keywords(texte):
        """Compte le nombre de mots-clés distincts détectés dans le texte."""
        matched_keywords = set()
        for critere, mots in KEYWORDS_STRICTS.items():
            for mot in mots:
                if re.search(mot, texte, re.IGNORECASE):
                    matched_keywords.add(mot)
        return len(matched_keywords)

    def get_matched_criteria(texte):
        """Retourne les critères matchés (pour info)."""
        matched = []
        for critere, mots in KEYWORDS_STRICTS.items():
            if any(re.search(mot, texte, re.IGNORECASE) for mot in mots):
                matched.append(critere)
        return matched

    # Compter les mots-clés distincts
    df["Nb_Mots_Cles"] = df["Texte_Brut"].apply(count_distinct_keywords)
    df["Criteres_Detectes"] = df["Texte_Brut"].apply(get_matched_criteria)

    # Garder les chunks avec au moins MIN_KEYWORDS_MATCHED mots-clés
    df_filtered = df[df["Nb_Mots_Cles"] >= MIN_KEYWORDS_MATCHED].copy()

    print(f"   Après filtre de densité : {len(df_filtered)}")

    # Distribution du nombre de mots-clés
    print("\n   📊 Distribution du nombre de mots-clés par chunk :")
    print(df_filtered["Nb_Mots_Cles"].describe().to_string())

    return df_filtered.reset_index(drop=True)


def aggressive_deduplication(df):
    """Déduplication agressive (seuil 0.65)."""
    print(f"\n🧹 Déduplication agressive (seuil={DEDUP_THRESHOLD})...")

    if len(df) == 0:
        return df

    vectorizer = TfidfVectorizer(max_features=5000, stop_words="english")
    tfidf_matrix = vectorizer.fit_transform(df["Texte_Brut"])
    cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)

    to_keep = []
    to_drop = set()
    for i in range(len(df)):
        if i in to_drop:
            continue
        to_keep.append(i)
        for j in range(i + 1, len(df)):
            if j not in to_drop and cosine_sim[i, j] > DEDUP_THRESHOLD:
                to_drop.add(j)

    df_dedup = df.iloc[to_keep].reset_index(drop=True)
    print(f"   Après déduplication : {len(df_dedup)} (supprimés : {len(to_drop)})")
    return df_dedup


def limit_per_company(df):
    """
    NOUVEAU FILTRE : Limite à MAX_CHUNKS_PER_COMPANY par entreprise.
    Garde les chunks avec le PLUS de mots-clés (les plus denses en info).
    """
    print(f"\n⚖️ Limitation à {MAX_CHUNKS_PER_COMPANY} chunks max par entreprise...")

    df_limited = df.sort_values("Nb_Mots_Cles", ascending=False) \
                   .groupby("Entreprise") \
                   .head(MAX_CHUNKS_PER_COMPANY) \
                   .reset_index(drop=True)

    print("\n   📊 Chunks par entreprise après limitation :")
    print(df_limited.groupby("Entreprise")["Chunk_ID"].count().to_string())

    return df_limited


def main():
    # 1. Charger
    df = pd.read_csv(INPUT_FILE)
    print(f"✅ Fichier chargé : {INPUT_FILE}\n")

    # 2. Appliquer les filtres dans l'ordre
    df = basic_filter(df)
    df = keyword_density_filter(df)
    df = aggressive_deduplication(df)
    df = limit_per_company(df)

    # ⭐ NOUVELLE LIGNE : Tri par Entreprise puis par Chunk_ID
    df = df.sort_values(by=["Entreprise", "Chunk_ID"]).reset_index(drop=True)

    # 3. Sauvegarder
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")

    print("\n" + "="*60)
    print(f"✅ TERMINÉ : {len(df)} chunks finaux")
    print(f"📁 Sauvegardé : {OUTPUT_FILE}")
    print("="*60)

    # 4. Statistiques finales
    print("\n📊 Répartition finale par entreprise :")
    print(df.groupby("Entreprise")["Chunk_ID"].count().to_string())

    print("\n📊 Répartition finale par critère :")
    for critere in KEYWORDS_STRICTS.keys():
        count = df["Criteres_Detectes"].apply(lambda x: critere in x).sum()
        print(f"   - {critere} : {count} chunks")

if __name__ == "__main__":
    main()