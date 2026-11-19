# 🏢 Évaluation Multicritère de la Performance des Entreprises : Approche Hybride MCDM-LLM

## 📝 Contexte et Problématique
L'évaluation de la performance globale d'une entreprise ne se limite plus aux seuls indicateurs financiers. Elle nécessite désormais de prendre en compte des dimensions qualitatives (stratégie, RSE, risques) souvent enfouies dans des données non structurées (rapports annuels, sites web). 

Ce projet propose une **approche hybride** combinant des méthodes d'aide à la décision multicritère (MCDM) et des grands modèles de langage (LLM). L'objectif est de construire un système automatisé, interprétable et déployé, capable de :
1. Traiter des données structurées (financières).
2. Extraire des scores qualitatifs à partir de textes via un LLM.
3. Fusionner ces critères via un modèle MCDM pour établir un classement/score de performance.

## 👥 Équipe
- **[Nom Prénom A]** : Data Engineering, EDA & Prétraitement
- **[Nom Prénom B]** : NLP, LLM & Extraction de texte
- **[Nom Prénom C]** : Data Science, MCDM & Interprétabilité
- **[Nom Prénom D]** : MLOps, Déploiement & Gestion de projet

## 🛠️ Technologies et Bibliothèques
- **Langage :** Python 3.10+
- **Data & ML :** Pandas, NumPy, Scikit-learn, LightGBM (ou XGBoost)
- **NLP & LLM :** Hugging Face (Transformers), OpenAI API (ou équivalent)
- **MCDM :** Implémentation sur mesure (ex: TOPSIS, AHP) 
- **Interprétabilité :** SHAP, Permutation Importance
- **Déploiement :** Streamlit (ou Flask)
- **Gestion de projet :** Git, GitHub

## 📂 Structure du Dépôt
```text
├── data/
│   ├── raw/                 # Données brutes (PDF, CSV téléchargés)
│   ├── processed/           # Données nettoyées et prêtes à l'emploi
│   └── mock/                # Données synthétiques pour le développement
├── src/
│   ├── data_preprocessing.py # Scripts de nettoyage (Personne A)
│   ├── llm_extraction.py     # Prompts et appels API LLM (Personne B)
│   ├── mcdm_models.py        # Algorithmes Baseline et Hybride (Personne C)
│   └── interpretability.py   # Analyse SHAP et erreurs (Personne C)
├── app/
│   └── streamlit_app.py      # Interface utilisateur web (Personne D)
├── notebooks/
│   └── exploration.ipynb     # EDA et tests (Bac à sable)
├── reports/                  # Livrables écrits et présentations
├── requirements.txt          # Dépendances Python
├── .env.example              # Modèle pour les variables d'environnement
└── README.md
