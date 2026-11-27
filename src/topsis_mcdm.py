"""
Implémentation complète de la méthode TOPSIS (Technique for Order of Preference
by Similarity to Ideal Solution) pour l'évaluation multicritère des entreprises.

Auteur : Toi (tout seul !)
Source : Hwang & Yoon (1981), méthode classique TOPSIS
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# --- CONFIGURATION ---
INPUT_FILE = Path("/Users/abdessalamabdessalam/Downloads/gem-data/data/processed/matrice_mcdm_finale.csv")
OUTPUT_DIR = Path("/Users/abdessalamabdessalam/Downloads/gem-data/data/processed")
OUTPUT_RESULTS = OUTPUT_DIR / "topsis_resultats.csv"
OUTPUT_GRAPH_DIR = OUTPUT_DIR / "figures"

# --- DÉFINITION DES CRITÈRES ---
# "benefit" : plus c'est haut, mieux c'est (ex: marge, ROE, scores ESG)
# "cost" : plus c'est bas, mieux c'est (ex: dette, capex)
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

# --- POIDS DES CRITÈRES ---
# La somme doit faire 1.0
# Justification : on donne plus de poids aux critères ESG (60%) qu'aux critères financiers (40%)
# car le projet vise une évaluation "durable" des entreprises.
WEIGHTS = {
    "Marge_Operationnelle": 0.10,
    "ROE": 0.10,
    "Marge_Cash_Flow": 0.10,
    "Dette_Equity": 0.05,
    "Capex_Revenue": 0.05,
    "Environnement": 0.20,
    "Social": 0.20,
    "Gouvernance": 0.20,
}

# Vérification
assert abs(sum(WEIGHTS.values()) - 1.0) < 1e-6, "La somme des poids doit être égale à 1.0"


def load_data():
    """Charge la matrice de décision finale."""
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"❌ Fichier introuvable : {INPUT_FILE}")
    df = pd.read_csv(INPUT_FILE)
    print(f"✅ Matrice chargée : {len(df)} entreprises, {len(df.columns)-1} critères\n")
    return df


def print_step(title):
    """Affiche un titre d'étape formaté."""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)


def step1_matrix(df):
    """Étape 1 : Matrice de décision initiale."""
    print_step("ÉTAPE 1 : Matrice de décision initiale")
    print(df.round(3).to_string(index=False))
    return df


def step2_normalize(df):
    """
    Étape 2 : Normalisation vectorielle (déjà faite pour le financier,
    mais on la refait pour être sûr que tous les critères sont sur la même échelle).
    """
    print_step("ÉTAPE 2 : Normalisation vectorielle")

    df_norm = df.copy()
    criteria_cols = [col for col in df.columns if col != "Entreprise"]

    for col in criteria_cols:
        denominator = np.sqrt(np.sum(df[col] ** 2))
        if denominator == 0:
            print(f"   ⚠️ Dénominateur nul pour {col}, normalisation ignorée.")
            continue
        df_norm[col] = df[col] / denominator

    print("Matrice normalisée :")
    print(df_norm.round(4).to_string(index=False))
    return df_norm


def step3_weighted(df_norm):
    """Étape 3 : Application des poids."""
    print_step("ÉTAPE 3 : Matrice pondérée")

    df_weighted = df_norm.copy()
    criteria_cols = [col for col in df_norm.columns if col != "Entreprise"]

    for col in criteria_cols:
        df_weighted[col] = df_norm[col] * WEIGHTS[col]

    print("Poids appliqués :")
    for col, weight in WEIGHTS.items():
        print(f"   - {col:25s} : {weight:.2f}")

    print("\nMatrice pondérée :")
    print(df_weighted.round(4).to_string(index=False))
    return df_weighted


def step4_ideal_solutions(df_weighted):
    """
    Étape 4 : Détermination des solutions idéales (A+) et anti-idéales (A-).
    - Pour les critères "benefit" : A+ = max, A- = min
    - Pour les critères "cost" : A+ = min, A- = max
    """
    print_step("ÉTAPE 4 : Solutions idéales (A+) et anti-idéales (A-)")

    criteria_cols = [col for col in df_weighted.columns if col != "Entreprise"]

    ideal_best = {}
    ideal_worst = {}

    for col in criteria_cols:
        if CRITERIA_TYPES[col] == "benefit":
            ideal_best[col] = df_weighted[col].max()
            ideal_worst[col] = df_weighted[col].min()
        else:  # cost
            ideal_best[col] = df_weighted[col].min()
            ideal_worst[col] = df_weighted[col].max()

    print("Solution idéale (A+) :")
    for col, val in ideal_best.items():
        print(f"   - {col:25s} : {val:.4f} ({CRITERIA_TYPES[col]})")

    print("\nSolution anti-idéale (A-) :")
    for col, val in ideal_worst.items():
        print(f"   - {col:25s} : {val:.4f}")

    return ideal_best, ideal_worst


def step5_distances(df_weighted, ideal_best, ideal_worst):
    """
    Étape 5 : Calcul des distances euclidiennes à A+ et A-.
    """
    print_step("ÉTAPE 5 : Distances euclidiennes (D+ et D-)")

    criteria_cols = [col for col in df_weighted.columns if col != "Entreprise"]

    d_plus = []
    d_minus = []

    for idx, row in df_weighted.iterrows():
        # Distance à la solution idéale (A+)
        dist_plus = np.sqrt(sum((row[col] - ideal_best[col])**2 for col in criteria_cols))
        # Distance à la solution anti-idéale (A-)
        dist_minus = np.sqrt(sum((row[col] - ideal_worst[col])**2 for col in criteria_cols))

        d_plus.append(dist_plus)
        d_minus.append(dist_minus)

    df_distances = df_weighted[["Entreprise"]].copy()
    df_distances["D_plus"] = d_plus
    df_distances["D_minus"] = d_minus

    print(df_distances.round(4).to_string(index=False))
    return df_distances


def step6_closeness(df_distances):
    """
    Étape 6 : Calcul du coefficient de proximité (CC).
    CC = D- / (D+ + D-)
    Plus CC est proche de 1, meilleure est l'entreprise.
    """
    print_step("ÉTAPE 6 : Coefficient de proximité (CC)")

    df_final = df_distances.copy()
    df_final["CC"] = df_final["D_minus"] / (df_final["D_plus"] + df_final["D_minus"])

    # Classement (1 = meilleur)
    df_final["Rang"] = df_final["CC"].rank(ascending=False).astype(int)

    # Trier par score décroissant
    df_final = df_final.sort_values("CC", ascending=False).reset_index(drop=True)

    print("Résultats TOPSIS (classement final) :")
    print(df_final.round(4).to_string(index=False))

    return df_final


def plot_results(df_final):
    """Génère les graphiques pour le rapport."""
    OUTPUT_GRAPH_DIR.mkdir(parents=True, exist_ok=True)

    # --- Graphique 1 : Barplot du score CC ---
    plt.figure(figsize=(10, 6))
    colors = sns.color_palette("viridis", len(df_final))
    bars = plt.bar(df_final["Entreprise"], df_final["CC"], color=colors, edgecolor="black")

    # Ajouter les valeurs sur les barres
    for bar, val in zip(bars, df_final["CC"]):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01,
                 f"{val:.3f}", ha="center", va="bottom", fontweight="bold")

    plt.title("Classement TOPSIS des entreprises (score CC)", fontsize=14, fontweight="bold")
    plt.xlabel("Entreprise", fontsize=12)
    plt.ylabel("Coefficient de Proximité (CC)", fontsize=12)
    plt.ylim(0, 1.1)
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(OUTPUT_GRAPH_DIR / "topsis_classement.png", dpi=150, bbox_inches="tight")
    plt.close()
    print(f"   📊 Graphique sauvegardé : topsis_classement.png")

    # --- Graphique 2 : Scatter D+ vs D- ---
    plt.figure(figsize=(10, 7))
    plt.scatter(df_final["D_plus"], df_final["D_minus"], s=200, c=range(len(df_final)),
                cmap="viridis", edgecolor="black", zorder=3)

    for idx, row in df_final.iterrows():
        plt.annotate(row["Entreprise"],
                     (row["D_plus"], row["D_minus"]),
                     xytext=(10, 10), textcoords="offset points",
                     fontsize=11, fontweight="bold")

    plt.title("Positionnement des entreprises (D+ vs D-)", fontsize=14, fontweight="bold")
    plt.xlabel("Distance à la solution idéale (D+)", fontsize=12)
    plt.ylabel("Distance à la solution anti-idéale (D-)", fontsize=12)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(OUTPUT_GRAPH_DIR / "topsis_scatter.png", dpi=150, bbox_inches="tight")
    plt.close()
    print(f"   📊 Graphique sauvegardé : topsis_scatter.png")

    # --- Graphique 3 : Heatmap des scores par critère ---
    # (Utile pour voir quel critère favorise quelle entreprise)
    plt.figure(figsize=(12, 6))
    sns.heatmap(df_final.set_index("Entreprise")[["D_plus", "D_minus", "CC"]],
                annot=True, fmt=".3f", cmap="RdYlGn", cbar_kws={"label": "Valeur"})
    plt.title("Détail des scores TOPSIS", fontsize=14, fontweight="bold")
    plt.tight_layout()
    plt.savefig(OUTPUT_GRAPH_DIR / "topsis_heatmap.png", dpi=150, bbox_inches="tight")
    plt.close()
    print(f"   📊 Graphique sauvegardé : topsis_heatmap.png")


def main():
    # 1. Charger
    df = load_data()

    # 2. Vérifier que tous les critères sont présents
    missing = [col for col in CRITERIA_TYPES.keys() if col not in df.columns]
    if missing:
        print(f"❌ Critères manquants dans le fichier : {missing}")
        return

    # 3. Étapes TOPSIS
    df_matrix = step1_matrix(df)
    df_norm = step2_normalize(df_matrix)
    df_weighted = step3_weighted(df_norm)
    ideal_best, ideal_worst = step4_ideal_solutions(df_weighted)
    df_distances = step5_distances(df_weighted, ideal_best, ideal_worst)
    df_final = step6_closeness(df_distances)

    # 4. Sauvegarder les résultats
    OUTPUT_RESULTS.parent.mkdir(parents=True, exist_ok=True)
    df_final.to_csv(OUTPUT_RESULTS, index=False, encoding="utf-8")
    print(f"\n💾 Résultats sauvegardés : {OUTPUT_RESULTS}")

    # 5. Graphiques
    print("\n🎨 Génération des graphiques...")
    plot_results(df_final)

    # 6. Résumé final
    print("\n" + "="*70)
    print("  🏆 CLASSEMENT FINAL TOPSIS")
    print("="*70)
    for idx, row in df_final.iterrows():
        print(f"  {row['Rang']}. {row['Entreprise']:20s} → CC = {row['CC']:.4f}")
    print("="*70)


if __name__ == "__main__":
    main()