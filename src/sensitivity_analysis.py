"""
Analyse de sensibilité du TOPSIS : test de 4 scénarios de pondération.
Permet de vérifier la robustesse du classement final.
Auteur : Toi (tout seul !)
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# --- CONFIGURATION ---
INPUT_FILE = Path("/Users/abdessalamabdessalam/Downloads/gem-data/data/processed/matrice_mcdm_finale.csv")
OUTPUT_DIR = Path("/Users/abdessalamabdessalam/Downloads/gem-data/data/processed")
OUTPUT_RESULTS = OUTPUT_DIR / "topsis_sensibilite.csv"
OUTPUT_GRAPH_DIR = OUTPUT_DIR / "figures"

# Types de critères
CRITERIA_TYPES = {
    "Marge_Operationnelle": "benefit",
    "ROE": "benefit",
    "Marge_Cash_Flow": "benefit",
    "Dette_Equity": "cost",
    "Capex_Revenue": "cost",
    "Environnement": "benefit",
    "Social": "benefit",
    "Gouvernance": "benefit",
}

# --- 4 SCÉNARIOS DE PONDÉRATION ---
SCENARIOS = {
    "Scénario 1 : Financier dominant (80% financier / 20% ESG)": {
        "Marge_Operationnelle": 0.20,
        "ROE": 0.20,
        "Marge_Cash_Flow": 0.20,
        "Dette_Equity": 0.10,
        "Capex_Revenue": 0.10,
        "Environnement": 0.0667,
        "Social": 0.0667,
        "Gouvernance": 0.0666,
    },
    "Scénario 2 : Équilibré (50% financier / 50% ESG)": {
        "Marge_Operationnelle": 0.10,
        "ROE": 0.10,
        "Marge_Cash_Flow": 0.10,
        "Dette_Equity": 0.10,
        "Capex_Revenue": 0.10,
        "Environnement": 0.1667,
        "Social": 0.1667,
        "Gouvernance": 0.1666,
    },
    "Scénario 3 : ESG dominant (20% financier / 80% ESG)": {
        "Marge_Operationnelle": 0.05,
        "ROE": 0.05,
        "Marge_Cash_Flow": 0.05,
        "Dette_Equity": 0.025,
        "Capex_Revenue": 0.025,
        "Environnement": 0.2667,
        "Social": 0.2667,
        "Gouvernance": 0.2666,
    },
    "Scénario 4 : Égalitaire (tous les critères à poids égal)": {
        "Marge_Operationnelle": 0.125,
        "ROE": 0.125,
        "Marge_Cash_Flow": 0.125,
        "Dette_Equity": 0.125,
        "Capex_Revenue": 0.125,
        "Environnement": 0.125,
        "Social": 0.125,
        "Gouvernance": 0.125,
    },
}


def topsis(df, weights):
    """
    Exécute TOPSIS sur un DataFrame avec des poids donnés.
    Retourne un DataFrame avec les scores CC et le rang.
    """
    criteria_cols = [col for col in df.columns if col != "Entreprise"]

    # 1. Normalisation vectorielle
    df_norm = df.copy()
    for col in criteria_cols:
        denominator = np.sqrt(np.sum(df[col] ** 2))
        if denominator != 0:
            df_norm[col] = df[col] / denominator

    # 2. Pondération
    df_weighted = df_norm.copy()
    for col in criteria_cols:
        df_weighted[col] = df_norm[col] * weights[col]

    # 3. Solutions idéales
    ideal_best = {}
    ideal_worst = {}
    for col in criteria_cols:
        if CRITERIA_TYPES[col] == "benefit":
            ideal_best[col] = df_weighted[col].max()
            ideal_worst[col] = df_weighted[col].min()
        else:
            ideal_best[col] = df_weighted[col].min()
            ideal_worst[col] = df_weighted[col].max()

    # 4. Distances
    d_plus = []
    d_minus = []
    for idx, row in df_weighted.iterrows():
        dist_plus = np.sqrt(sum((row[col] - ideal_best[col])**2 for col in criteria_cols))
        dist_minus = np.sqrt(sum((row[col] - ideal_worst[col])**2 for col in criteria_cols))
        d_plus.append(dist_plus)
        d_minus.append(dist_minus)

    # 5. Score CC
    df_result = df[["Entreprise"]].copy()
    df_result["D_plus"] = d_plus
    df_result["D_minus"] = d_minus
    df_result["CC"] = df_result["D_minus"] / (df_result["D_plus"] + df_result["D_minus"])
    df_result["Rang"] = df_result["CC"].rank(ascending=False).astype(int)

    return df_result


def main():
    # 1. Charger les données
    if not INPUT_FILE.exists():
        print(f"❌ Fichier introuvable : {INPUT_FILE}")
        return

    df = pd.read_csv(INPUT_FILE)
    print(f"✅ Matrice chargée : {len(df)} entreprises\n")

    # 2. Vérifier la somme des poids de chaque scénario
    print("🔍 Vérification des poids :")
    for name, weights in SCENARIOS.items():
        total = sum(weights.values())
        status = "✅" if abs(total - 1.0) < 1e-6 else "❌"
        print(f"   {status} {name} : somme = {total:.4f}")

    # 3. Exécuter TOPSIS pour chaque scénario
    print("\n🚀 Exécution du TOPSIS pour chaque scénario...\n")

    all_results = {}
    for name, weights in SCENARIOS.items():
        print(f"   📊 {name}")
        result = topsis(df, weights)
        all_results[name] = result
        print(result.round(3).to_string(index=False))
        print()

    # 4. Construire le tableau comparatif des classements
    print("="*70)
    print("  📊 TABLEAU COMPARATIF DES CLASSEMENTS")
    print("="*70)

    df_comparison = df[["Entreprise"]].copy()
    for name, result in all_results.items():
        # Nom court pour la colonne
        short_name = name.split(" : ")[0]
        df_comparison[short_name] = result.set_index("Entreprise").loc[df["Entreprise"], "Rang"].values

    print(df_comparison.to_string(index=False))

    # 5. Sauvegarder
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Sauvegarder les scores CC détaillés
    df_scores = df[["Entreprise"]].copy()
    for name, result in all_results.items():
        short_name = name.split(" : ")[0]
        df_scores[f"{short_name}_CC"] = result.set_index("Entreprise").loc[df["Entreprise"], "CC"].values
        df_scores[f"{short_name}_Rang"] = result.set_index("Entreprise").loc[df["Entreprise"], "Rang"].values

    df_scores.to_csv(OUTPUT_RESULTS, index=False, encoding="utf-8")
    print(f"\n💾 Résultats sauvegardés : {OUTPUT_RESULTS}")

    # 6. Graphiques
    print("\n🎨 Génération des graphiques...")
    OUTPUT_GRAPH_DIR.mkdir(parents=True, exist_ok=True)

    # --- Graphique 1 : Barplot groupé des scores CC ---
    df_plot = df_scores.set_index("Entreprise")[[col for col in df_scores.columns if col.endswith("_CC")]]
    df_plot.columns = [col.replace("_CC", "") for col in df_plot.columns]

    plt.figure(figsize=(14, 7))
    df_plot.plot(kind="bar", figsize=(14, 7), colormap="viridis", edgecolor="black")
    plt.title("Analyse de sensibilité : Scores CC selon les scénarios de pondération",
              fontsize=14, fontweight="bold")
    plt.xlabel("Entreprise", fontsize=12)
    plt.ylabel("Coefficient de Proximité (CC)", fontsize=12)
    plt.xticks(rotation=0)
    plt.legend(title="Scénarios", bbox_to_anchor=(1.05, 1), loc="upper left")
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(OUTPUT_GRAPH_DIR / "sensibilite_scores.png", dpi=150, bbox_inches="tight")
    plt.close()
    print(f"   📊 Graphique sauvegardé : sensibilite_scores.png")

    # --- Graphique 2 : Heatmap des rangs ---
    plt.figure(figsize=(12, 6))
    df_ranks = df_comparison.set_index("Entreprise")
    sns.heatmap(df_ranks, annot=True, fmt="d", cmap="RdYlGn_r",
                cbar_kws={"label": "Rang (1 = meilleur)"}, linewidths=0.5)
    plt.title("Analyse de sensibilité : Classement des entreprises selon les scénarios",
              fontsize=14, fontweight="bold")
    plt.xlabel("Scénarios", fontsize=12)
    plt.ylabel("Entreprise", fontsize=12)
    plt.tight_layout()
    plt.savefig(OUTPUT_GRAPH_DIR / "sensibilite_rangs.png", dpi=150, bbox_inches="tight")
    plt.close()
    print(f"   📊 Graphique sauvegardé : sensibilite_rangs.png")

    # --- Graphique 3 : Évolution du rang (ligne) ---
    fig, ax = plt.subplots(figsize=(12, 7))  # <-- On crée un objet 'ax'
    for entreprise in df_comparison["Entreprise"]:
        rangs = df_comparison[df_comparison["Entreprise"] == entreprise].drop(columns="Entreprise").values.flatten()
        ax.plot(range(len(rangs)), rangs, marker="o", linewidth=2, markersize=10, label=entreprise)

    ax.set_title("Évolution du rang selon les scénarios de pondération",
                 fontsize=14, fontweight="bold")
    ax.set_xlabel("Scénario", fontsize=12)
    ax.set_ylabel("Rang (1 = meilleur)", fontsize=12)
    ax.set_xticks(range(len(df_comparison.columns) - 1))
    ax.set_xticklabels([col for col in df_comparison.columns if col != "Entreprise"], rotation=15)
    ax.set_yticks(range(1, len(df_comparison) + 1))
    ax.invert_yaxis()  # <-- Maintenant ça marche (sur 'ax', pas sur 'plt')
    ax.legend(title="Entreprise", bbox_to_anchor=(1.05, 1), loc="upper left")
    ax.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(OUTPUT_GRAPH_DIR / "sensibilite_evolution.png", dpi=150, bbox_inches="tight")
    plt.close()
    print(f"   📊 Graphique sauvegardé : sensibilite_evolution.png")

    # 7. Synthèse
    print("\n" + "="*70)
    print("  🏆 SYNTHÈSE : STABILITÉ DU CLASSEMENT")
    print("="*70)

    # Pour chaque entreprise, calculer l'écart-type de son rang
    print("\n📊 Variation du rang par entreprise :")
    for _, row in df_comparison.iterrows():
        rangs = row.drop("Entreprise").values
        variation = rangs.max() - rangs.min()
        status = "✅ Stable" if variation <= 1 else "⚠️ Variable" if variation <= 2 else "❌ Instable"
        print(f"   {row['Entreprise']:20s} : rangs = {list(rangs)} | variation = {variation} | {status}")

    print("\n💡 INTERPRÉTATION :")
    print("   - Si la variation est faible (0-1), le classement est robuste aux poids.")
    print("   - Si la variation est forte (>=2), le classement dépend fortement des priorités.")



if __name__ == "__main__":
    main()