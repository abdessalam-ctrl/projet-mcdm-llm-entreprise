"""
Fusion des données financières normalisées et des scores ESG du LLM.
Version corrigée : gestion des séparateurs et des virgules décimales.
"""

import pandas as pd
from pathlib import Path

# --- CONFIGURATION ---
FINANCIAL_FILE = Path("/Users/abdessalamabdessalam/Downloads/gem-data/data/processed/financial_normalized.csv")
ESG_FILE = Path("/Users/abdessalamabdessalam/Downloads/gem-data/data/processed/scores_agreges.csv")
OUTPUT_FILE = Path("/Users/abdessalamabdessalam/Downloads/gem-data/data/processed/matrice_mcdm_finale.csv")


def clean_numeric_column(series):
    """
    Nettoie une colonne numérique :
    - Remplace les virgules décimales par des points (5,98 → 5.98)
    - Convertit en float
    - Gère les valeurs non numériques (les remplace par NaN)
    """
    # Si c'est déjà numérique, on retourne tel quel
    if pd.api.types.is_numeric_dtype(series):
        return series

    # Sinon, on nettoie
    cleaned = (
        series.astype(str)
        .str.replace(",", ".", regex=False)  # Virgule → point
        .str.replace(" ", "", regex=False)   # Enlève les espaces
        .str.replace("%", "", regex=False)   # Enlève les %
        .str.replace("€", "", regex=False)   # Enlève les €
        .str.replace("$", "", regex=False)   # Enlève les $
    )

    # Conversion en float (les erreurs deviennent NaN)
    return pd.to_numeric(cleaned, errors="coerce")


def load_and_clean_csv(file_path: Path, name: str):
    """
    Charge un CSV en gérant automatiquement les problèmes de séparateur
    et de virgule décimale.
    """
    print(f"\n📂 Chargement de {name} : {file_path}")

    # Lecture avec détection automatique du séparateur
    df = pd.read_csv(
        file_path,
        sep=None,              # Détection automatique (virgule, point-virgule, tab)
        engine="python",       # Nécessaire pour sep=None
        decimal=",",           # Gère les virgules décimales (5,98 → 5.98)
        encoding="utf-8-sig",  # Gère les BOM (fichiers Excel)
    )

    print(f"   ✅ {len(df)} lignes, {len(df.columns)} colonnes")
    print(f"   Colonnes : {df.columns.tolist()}")

    return df


def main():
    # 1. Vérifier que les fichiers existent
    if not FINANCIAL_FILE.exists():
        print(f"❌ Fichier financier introuvable : {FINANCIAL_FILE}")
        return
    if not ESG_FILE.exists():
        print(f"❌ Fichier ESG introuvable : {ESG_FILE}")
        return

    # 2. Charger les données (avec nettoyage)
    df_fin = load_and_clean_csv(FINANCIAL_FILE, "Données financières")
    df_esg = load_and_clean_csv(ESG_FILE, "Scores ESG")

    # 3. Nettoyer les colonnes numériques (au cas où)
    print("\n🧹 Nettoyage des colonnes numériques...")

    for df, name in [(df_fin, "Financier"), (df_esg, "ESG")]:
        for col in df.columns:
            if col != "Entreprise":
                # Vérifier si la colonne est censée être numérique
                try:
                    df[col] = clean_numeric_column(df[col])
                except Exception as e:
                    print(f"   ⚠️ Impossible de nettoyer {col} : {e}")
        print(f"   ✅ {name} nettoyé")

    # 4. Vérifier les noms d'entreprises
    print("\n🔍 Vérification des noms d'entreprises :")
    print(f"   Financier : {df_fin['Entreprise'].tolist()}")
    print(f"   ESG       : {df_esg['Entreprise'].tolist()}")

    # 5. Harmoniser les noms
    name_mapping = {
        "TotalEnergies": "TotalEnergies",
        "TOTAL": "TotalEnergies",
        "Total": "TotalEnergies",
        "Shell": "Shell",
        "SHELL": "Shell",
        "Eni": "Eni",
        "ENI": "Eni",
        "Aramco": "Aramco",
        "Saudi Aramco": "Aramco",
        "SAUDI ARAMCO": "Aramco",
    }

    if "Entreprise" in df_fin.columns:
        df_fin["Entreprise"] = df_fin["Entreprise"].replace(name_mapping)
    if "Entreprise" in df_esg.columns:
        df_esg["Entreprise"] = df_esg["Entreprise"].replace(name_mapping)

    # 6. Fusion
    print("\n🔗 Fusion des deux jeux de données...")
    df_final = pd.merge(df_fin, df_esg, on="Entreprise", how="inner")

    # 7. Vérifier les pertes
    if len(df_final) < len(df_fin):
        print(f"⚠️ Attention : {len(df_fin) - len(df_final)} entreprise(s) perdue(s).")
        print("   Vérifie l'orthographe des noms d'entreprises.")
    else:
        print(f"   ✅ {len(df_final)} entreprises fusionnées avec succès.")

    # 8. Normaliser les scores ESG (1-10 → 0-1)
    print("\n⚖️ Normalisation des scores ESG (1-10 → 0-1)...")
    esg_columns = [col for col in df_esg.columns if col != "Entreprise"]
    for col in esg_columns:
        if col in df_final.columns:
            df_final[col] = pd.to_numeric(df_final[col], errors="coerce") / 10.0
            print(f"   - {col} : normalisé")

    # 9. Réorganiser les colonnes
    financial_cols = [col for col in df_fin.columns if col != "Entreprise"]
    esg_cols = [col for col in df_esg.columns if col != "Entreprise"]
    df_final = df_final[["Entreprise"] + financial_cols + esg_cols]

    # 10. Sauvegarder
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df_final.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")

    print("\n" + "="*60)
    print(f"✅ MATRICE MCDM FINALE SAUVEGARDÉE")
    print(f"📁 Fichier : {OUTPUT_FILE}")
    print(f"📊 Dimensions : {df_final.shape[0]} entreprises x {df_final.shape[1]-1} critères")
    print("="*60)

    # 11. Aperçu avec vérification des valeurs
    print("\n👀 Aperçu de la matrice finale (valeurs arrondies à 3 décimales) :")
    print(df_final.round(3).to_string(index=False))

    # 12. Vérification : les scores sont-ils bien entre 0 et 1 ?
    print("\n🔍 Vérification des valeurs :")
    for col in financial_cols + esg_cols:
        if col in df_final.columns:
            min_val = df_final[col].min()
            max_val = df_final[col].max()
            if max_val > 1.0:
                print(f"   ⚠️ {col} : max = {max_val:.2f} (> 1.0, vérifier la normalisation)")
            else:
                print(f"   ✅ {col} : [{min_val:.2f} - {max_val:.2f}]")


if __name__ == "__main__":
    main()