"""
Prétraitement des données financières structurées.
- Sélection des critères pertinents
- Gestion des valeurs manquantes
- Normalisation vectorielle (pour TOPSIS)
- Préparation de la matrice finale
Auteur : Toi (tout seul !)
"""

import pandas as pd
import numpy as np
from pathlib import Path

# --- CONFIGURATION ---
INPUT_FILE = Path("/Users/abdessalamabdessalam/Downloads/gem-data/data/raw/structured_data_donnees_financieres.csv")
OUTPUT_DIR = Path("/Users/abdessalamabdessalam/Downloads/gem-data/data/processed")
OUTPUT_NORMALIZED = OUTPUT_DIR / "financial_normalized.csv"
OUTPUT_MATRIX = OUTPUT_DIR / "matrice_mcdm_finale.csv"

# --- DÉFINITION DES CRITÈRES FINANCIERS ---
# type: "benefit" (plus c'est haut, mieux c'est) ou "cost" (plus c'est bas, mieux c'est)
CRITERES_FINANCIERS = {
    "operating_margin": {"type": "benefit", "label": "Marge_Operationnelle"},
    "ROE":              {"type": "benefit", "label": "ROE"},
    "cash_flow_margin": {"type": "benefit", "label": "Marge_Cash_Flow"},
    "debt_to_equity":   {"type": "cost",    "label": "Dette_Equity"},
    "capex_to_revenue": {"type": "cost",    "label": "Capex_Revenue"},  # Plus le capex est élevé, plus c'est risqué
}


def load_data():
    """Charge le CSV brut."""
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"❌ Fichier introuvable : {INPUT_FILE}")
    df = pd.read_csv(INPUT_FILE)
    print(f"✅ {len(df)} lignes chargées ({df['company'].nunique()} entreprises)")
    return df


def select_latest_year(df):
    """
    Garde uniquement l'année la plus récente par entreprise.
    (Optionnel : si tu veux comparer sur plusieurs années, adapte cette fonction)
    """
    df["fiscal_year"] = pd.to_numeric(df["fiscal_year"], errors="coerce")
    df_latest = df.sort_values("fiscal_year").groupby("company").tail(1).copy()
    print(f"📅 Année la plus récente conservée par entreprise : {df_latest['fiscal_year'].unique()}")
    return df_latest


def select_criteria(df):
    """Sélectionne uniquement les colonnes pertinentes pour le MCDM."""
    cols_to_keep = ["company"] + list(CRITERES_FINANCIERS.keys())
    df_selected = df[cols_to_keep].copy()
    print(f"🎯 {len(CRITERES_FINANCIERS)} critères financiers sélectionnés : {list(CRITERES_FINANCIERS.keys())}")
    return df_selected


def handle_missing_values(df):
    """Remplace les valeurs manquantes par la médiane sectorielle."""
    print("\n🔧 Gestion des valeurs manquantes...")
    for col in CRITERES_FINANCIERS.keys():
        nb_na = df[col].isna().sum()
        if nb_na > 0:
            median_val = df[col].median()
            df[col] = df[col].fillna(median_val)
            print(f"   - {col} : {nb_na} valeur(s) remplacée(s) par la médiane ({median_val:.4f})")
    return df


def vector_normalization(df):
    """
    Normalisation vectorielle (recommandée pour TOPSIS).
    r_ij = x_ij / sqrt(sum(x_ij^2))
    """
    print("\n⚖️ Normalisation vectorielle...")
    df_norm = df.copy()

    for col in CRITERES_FINANCIERS.keys():
        # Calcul de la racine de la somme des carrés
        denominator = np.sqrt(np.sum(df[col] ** 2))
        if denominator == 0:
            print(f"   ⚠️ Attention : dénominateur nul pour {col}, normalisation ignorée.")
            continue
        df_norm[col] = df[col] / denominator

    print("   ✅ Normalisation terminée.")
    return df_norm


def rename_columns(df):
    """Renomme les colonnes pour plus de lisibilité dans le rapport."""
    rename_map = {"company": "Entreprise"}
    for col, info in CRITERES_FINANCIERS.items():
        rename_map[col] = info["label"]
    return df.rename(columns=rename_map)


def main():
    # 1. Charger
    df = load_data()

    # 2. Garder la dernière année
    df = select_latest_year(df)

    # 3. Sélectionner les critères
    df = select_criteria(df)

    # 4. Gérer les NaN
    df = handle_missing_values(df)

    # 5. Sauvegarder la version brute sélectionnée (utile pour le rapport)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_DIR / "financial_selected.csv", index=False, encoding="utf-8")
    print(f"\n💾 Données sélectionnées sauvegardées : financial_selected.csv")

    # 6. Normalisation vectorielle
    df_norm = vector_normalization(df)

    # 7. Renommer les colonnes
    df_norm_renamed = rename_columns(df_norm)

    # 8. Sauvegarder la version normalisée
    df_norm_renamed.to_csv(OUTPUT_NORMALIZED, index=False, encoding="utf-8")
    print(f"💾 Données normalisées sauvegardées : {OUTPUT_NORMALIZED}")

    # 9. Aperçu final
    print("\n" + "="*60)
    print("📊 APERÇU DES DONNÉES NORMALISÉES")
    print("="*60)
    print(df_norm_renamed.to_string(index=False))

    # 10. Sauvegarde de la matrice finale (à fusionner avec les scores LLM)
    print("\n" + "="*60)
    print("🔗 PROCHAINE ÉTAPE : Fusionner avec les scores LLM")
    print("="*60)
    print("Le fichier 'financial_normalized.csv' est prêt.")



if __name__ == "__main__":
    main()