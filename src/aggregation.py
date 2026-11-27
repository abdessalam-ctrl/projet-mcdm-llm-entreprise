"""
Agrégation des scores LLM par entreprise et par critère.
Auteur : Toi (tout seul !)
"""

import pandas as pd
import numpy as np
from pathlib import Path

# --- CONFIGURATION ---
INPUT_FILE = Path("/Users/abdessalamabdessalam/Downloads/gem-data/data/processed/chunks_scored.csv")  # Adapte le nom si tu l'as nommé autrement
OUTPUT_FILE = Path("/Users/abdessalamabdessalam/Downloads/gem-data/data/processed/scores_agreges.csv")

def main():
    # 1. Charger les données
    if not INPUT_FILE.exists():
        print(f"❌ Fichier introuvable : {INPUT_FILE}")
        return

    df = pd.read_csv(INPUT_FILE)
    print(f"✅ {len(df)} lignes chargées\n")

    # 2. Nettoyage
    print("🧹 Nettoyage...")

    # Garder uniquement les chunks pertinents
    df_pertinents = df[df["Pertinent"] == True].copy()
    print(f"   - Chunks pertinents : {len(df_pertinents)} / {len(df)}")

    # Enlever les scores aberrants (0 alors que pertinent, ou score > 10)
    df_pertinents = df_pertinents[
        (df_pertinents["Score"] > 0) & (df_pertinents["Score"] <= 10)
    ]
    print(f"   - Après nettoyage des scores aberrants : {len(df_pertinents)}")

    # 3. Agrégation : moyenne des scores par entreprise et par critère
    print("\n📊 Agrégation par entreprise et par critère...")

    df_agg = df_pertinents.groupby(["Entreprise", "Critere_Evalue"]).agg(
        Score_Moyen=("Score", "mean"),
        Score_Median=("Score", "median"),
        Nb_Chunks=("Score", "count"),
        Score_Min=("Score", "min"),
        Score_Max=("Score", "max")
    ).reset_index()

    # Arrondir les scores à 2 décimales
    df_agg["Score_Moyen"] = df_agg["Score_Moyen"].round(2)
    df_agg["Score_Median"] = df_agg["Score_Median"].round(2)

    print(f"   - {len(df_agg)} combinaisons Entreprise x Critère")

    # 4. Transformer en tableau pivot (une ligne par entreprise, une colonne par critère)
    print("\n🔄 Création du tableau pivot...")

    df_pivot = df_agg.pivot(
        index="Entreprise",
        columns="Critere_Evalue",
        values="Score_Moyen"
    ).reset_index()

    # 5. Gestion des valeurs manquantes
    # Si une entreprise n'a pas de score pour un critère, on met la moyenne sectorielle
    print("\n🔧 Gestion des valeurs manquantes...")
    criteres = [col for col in df_pivot.columns if col != "Entreprise"]

    for critere in criteres:
        if df_pivot[critere].isna().any():
            moyenne_secteur = df_pivot[critere].mean()
            nb_manquants = df_pivot[critere].isna().sum()
            print(f"   - {critere} : {nb_manquants} valeur(s) manquante(s), remplacée(s) par {moyenne_secteur:.2f}")
            df_pivot[critere] = df_pivot[critere].fillna(moyenne_secteur)

    # 6. Sauvegarde
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df_pivot.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")

    print("\n" + "="*50)
    print(f"✅ TERMINÉ")
    print(f"📁 Sauvegardé : {OUTPUT_FILE}")
    print(f"📊 Tableau final : {len(df_pivot)} entreprises x {len(criteres)} critères")
    print("="*50)

    # 7. Aperçu
    print("\n👀 Aperçu du tableau pivot :")
    print(df_pivot.to_string(index=False))

    # 8. Sauvegarde aussi la version détaillée (utile pour l'interprétabilité)
    df_agg.to_csv(OUTPUT_FILE.parent / "scores_agreges_detaille.csv", index=False, encoding="utf-8")
    print(f"\n📁 Version détaillée sauvegardée : scores_agreges_detaille.csv")

if __name__ == "__main__":
    main()