# 🏢 Évaluation Multicritère de la Performance des Entreprises : Approche Hybride MCDM-LLM

> **Projet réalisé dans le cadre du cursus IA & Machine Learning - École Centrale**
> 
> Évaluation de la performance globale de 4 majors pétrolières en combinant données financières structurées et données textuelles non structurées analysées par un LLM, via la méthode multicritère TOPSIS.

---

## 📑 Table des matières

1. [Contexte et Problématique](#1-contexte-et-problématique)
2. [Choix du Secteur et des Entreprises](#2-choix-du-secteur-et-des-entreprises)
3. [Méthodologie Globale](#3-méthodologie-globale)
4. [Fondements Théoriques](#4-fondements-théoriques)
5. [Explication Détaillée des Scripts](#5-explication-détaillée-des-scripts)
6. [Défis Rencontrés et Solutions](#6-défis-rencontrés-et-solutions)
7. [Résultats et Interprétation](#7-résultats-et-interprétation)
8. [Structure du Dépôt](#8-structure-du-dépôt)
9. [Installation et Exécution](#9-installation-et-exécution)
10. [Livrables](#10-livrables)

---

## 1. Contexte et Problématique

L'évaluation de la performance d'une entreprise ne se limite plus aux seuls indicateurs financiers. Les investisseurs, régulateurs et parties prenantes exigent désormais une vision holistique intégrant des dimensions **extra-financières** (Environnement, Social, Gouvernance - ESG). Or, ces informations sont souvent **enfouies dans des documents non structurés** (rapports annuels, rapports de durabilité, sites web) et sont difficilement exploitables par des méthodes quantitatives classiques.

**Problématique :** Comment évaluer objectivement et de manière reproductible la performance globale d'entreprises, en combinant des données hétérogènes (chiffres structurés et texte non structuré) ?

**Notre réponse :** Une approche hybride qui utilise :
- Des **données structurées** (ratios financiers) traitées par des méthodes statistiques classiques.
- Des **données non structurées** (rapports PDF) analysées par un **Grand Modèle de Langage (LLM)** pour en extraire des scores ESG.
- Une **méthode MCDM (TOPSIS)** pour agréger ces critères hétérogènes en un classement unique et interprétable.

---

## 2. Choix du Secteur et des Entreprises

### 2.1 Pourquoi le secteur de l'énergie ?

Le secteur pétrolier et gazier a été choisi pour trois raisons principales :

1. **Enjeu environnemental majeur :** C'est le secteur le plus scruté en matière d'émissions de carbone (Scope 1, 2, 3) et de transition énergétique. Les rapports de durabilité y sont particulièrement détaillés, ce qui fournit une matière riche pour le LLM.
2. **Hétérogénéité des stratégies :** Les majors pétrolières ont des stratégies de transition très différentes (TotalEnergies mise sur le solaire et l'éolien, Shell sur le gaz naturel, Aramco reste focalisé sur les hydrocarbures). Cette diversité rend le classement MCDM pertinent.
3. **Disponibilité et qualité des données :** Les entreprises cotées publient des rapports annuels et de durabilité normalisés (CSRD en Europe, SASB au niveau international), ce qui garantit une base de données fiable et comparable.

### 2.2 Pourquoi ces 4 entreprises ?

- **Shell** (Royaume-Uni) : Leader européen, stratégie de transition modérée.
- **Eni** (Italie) : Fortement engagé dans les renouvelables (solaire, éolien).
- **TotalEnergies** (France) : Stratégie multi-énergies (pétrole, gaz, renouvelables, électricité).
- **Saudi Aramco** (Arabie Saoudite) : Le plus grand producteur mondial, stratégie focalisée sur les hydrocarbures.

Ces 4 entreprises représentent **4 modèles stratégiques distincts**, ce qui permet de tester la robustesse de notre modèle face à des profils variés.

---

## 3. Méthodologie Globale

Le pipeline se décompose en **7 étapes séquentielles** :
# 🏢 Évaluation Multicritère de la Performance des Entreprises : Approche Hybride MCDM-LLM

> **Projet réalisé dans le cadre du cursus IA & Machine Learning - École Centrale**
> 
> Évaluation de la performance globale de 4 majors pétrolières en combinant données financières structurées et données textuelles non structurées analysées par un LLM, via la méthode multicritère TOPSIS.

---

## 📑 Table des matières

1. [Contexte et Problématique](#1-contexte-et-problématique)
2. [Choix du Secteur et des Entreprises](#2-choix-du-secteur-et-des-entreprises)
3. [Méthodologie Globale](#3-méthodologie-globale)
4. [Fondements Théoriques](#4-fondements-théoriques)
5. [Explication Détaillée des Scripts](#5-explication-détaillée-des-scripts)
6. [Défis Rencontrés et Solutions](#6-défis-rencontrés-et-solutions)
7. [Résultats et Interprétation](#7-résultats-et-interprétation)
8. [Structure du Dépôt](#8-structure-du-dépôt)
9. [Installation et Exécution](#9-installation-et-exécution)
10. [Livrables](#10-livrables)

---

## 1. Contexte et Problématique

L'évaluation de la performance d'une entreprise ne se limite plus aux seuls indicateurs financiers. Les investisseurs, régulateurs et parties prenantes exigent désormais une vision holistique intégrant des dimensions **extra-financières** (Environnement, Social, Gouvernance - ESG). Or, ces informations sont souvent **enfouies dans des documents non structurés** (rapports annuels, rapports de durabilité, sites web) et sont difficilement exploitables par des méthodes quantitatives classiques.

**Problématique :** Comment évaluer objectivement et de manière reproductible la performance globale d'entreprises, en combinant des données hétérogènes (chiffres structurés et texte non structuré) ?

**Notre réponse :** Une approche hybride qui utilise :
- Des **données structurées** (ratios financiers) traitées par des méthodes statistiques classiques.
- Des **données non structurées** (rapports PDF) analysées par un **Grand Modèle de Langage (LLM)** pour en extraire des scores ESG.
- Une **méthode MCDM (TOPSIS)** pour agréger ces critères hétérogènes en un classement unique et interprétable.

---

## 2. Choix du Secteur et des Entreprises

### 2.1 Pourquoi le secteur de l'énergie ?

Le secteur pétrolier et gazier a été choisi pour trois raisons principales :

1. **Enjeu environnemental majeur :** C'est le secteur le plus scruté en matière d'émissions de carbone (Scope 1, 2, 3) et de transition énergétique. Les rapports de durabilité y sont particulièrement détaillés, ce qui fournit une matière riche pour le LLM.
2. **Hétérogénéité des stratégies :** Les majors pétrolières ont des stratégies de transition très différentes (TotalEnergies mise sur le solaire et l'éolien, Shell sur le gaz naturel, Aramco reste focalisé sur les hydrocarbures). Cette diversité rend le classement MCDM pertinent.
3. **Disponibilité et qualité des données :** Les entreprises cotées publient des rapports annuels et de durabilité normalisés (CSRD en Europe, SASB au niveau international), ce qui garantit une base de données fiable et comparable.

### 2.2 Pourquoi ces 4 entreprises ?

- **Shell** (Royaume-Uni) : Leader européen, stratégie de transition modérée.
- **Eni** (Italie) : Fortement engagé dans les renouvelables (solaire, éolien).
- **TotalEnergies** (France) : Stratégie multi-énergies (pétrole, gaz, renouvelables, électricité).
- **Saudi Aramco** (Arabie Saoudite) : Le plus grand producteur mondial, stratégie focalisée sur les hydrocarbures.

Ces 4 entreprises représentent **4 modèles stratégiques distincts**, ce qui permet de tester la robustesse de notre modèle face à des profils variés.

---

## 3. Méthodologie Globale

Le pipeline se décompose en **7 étapes séquentielles** :
┌─────────────────────────────────────────────────────────────────┐
│ 1. EXTRACTION PDF → Chunking sémantique + Context Header │
│ (PyMuPDF + RecursiveCharacterTextSplitter) │
└────────────────────────────┬────────────────────────────────────┘
▼
┌─────────────────────────────────────────────────────────────────┐
│ 2. FILTRAGE → Sélection des chunks pertinents (ESG) │
│ (Mots-clés stricts + Densité + Déduplication TF-IDF) │
└────────────────────────────┬────────────────────────────────────┘
▼
┌─────────────────────────────────────────────────────────────────┐
│ 3. SCORING LLM → Notes 1-10 par critère ESG │
│ (Groq API + Windowed Scoring + Multi-critères) │
└────────────────────────────┬────────────────────────────────────┘
▼
┌─────────────────────────────────────────────────────────────────┐
│ 4. AGRÉGATION → Moyenne des scores par entreprise │
│ (Pandas groupby) │
└────────────────────────────┬────────────────────────────────────┘
▼
┌─────────────────────────────────────────────────────────────────┐
│ 5. PRÉTRAITEMENT FINANCIER → Normalisation vectorielle │
│ (Sélection critères + Imputation médiane + Normalisation) │
└────────────────────────────┬────────────────────────────────────┘
▼
┌─────────────────────────────────────────────────────────────────┐
│ 6. FUSION → Matrice de décision MCDM │
│ (Merge financier + ESG) │
└────────────────────────────┬────────────────────────────────────┘
▼
┌─────────────────────────────────────────────────────────────────┐
│ 7. TOPSIS → Classement final + Analyse de sensibilité │
│ (Coefficient de proximité CC + 4 scénarios de pondération) │
└─────────────────────────────────────────────────────────────────┘


---

## 4. Fondements Théoriques

### 4.1 Le Chunking Sémantique

Les rapports annuels font parfois 500 pages. Un LLM a une fenêtre de contexte limitée (tokens). Il faut donc **découper** le texte en morceaux (chunks) exploitables. Un découpage naïf (par taille fixe) coupe les phrases en deux et fait perdre le sens.

**Solution :** Utilisation de `RecursiveCharacterTextSplitter` (LangChain) qui respecte la hiérarchie suivante :
1. Couper aux doubles sauts de ligne (paragraphes).
2. Si trop long, couper aux phrases (`. `, `? `, `! `).
3. En dernier recours, couper aux mots.

Un **chevauchement (overlap) de 200 caractères** est ajouté pour ne pas perdre le contexte à la frontière entre deux chunks.

### 4.2 Le Context Header

Chaque chunk est préfixé par : `[Contexte : Rapport de {Entreprise}, fichier '{Nom}', page {N}]`. Cela permet au LLM de savoir **d'où vient l'extrait** et d'éviter les erreurs d'interprétation.

### 4.3 Le Filtrage des Chunks

Pour ne pas envoyer 250 Mo de texte au LLM (coûteux et lent), on filtre les chunks en 3 étapes :

1. **Filtre basique :** Minimum 100 mots, minimum 60% de lettres (élimine les tableaux de chiffres), pas de séquences de 5 chiffres consécutifs.
2. **Filtre de densité :** Le chunk doit contenir au moins **3 mots-clés distincts** liés aux critères ESG (carbon, emission, safety, board, etc.).
3. **Déduplication TF-IDF :** Calcul de la similarité cosinus entre tous les chunks. Si deux chunks sont similaires à plus de 75%, on ne garde que le premier (élimine les répétitions).

**Résultat :** Passage de ~2600 chunks bruts à ~140 chunks pertinents.

### 4.4 Le Scoring LLM (Windowed Scoring)

Chaque chunk est évalué par un LLM (Groq, modèle `openai/gpt-oss-20b`) sur une échelle de 1 à 10. Pour éviter le biais du "chunk isolé", on utilise une **fenêtre glissante de 3 chunks** :


[Chunk précédent] → [CHUNK CIBLE] → [Chunk suivant]

Le LLM reçoit les 3 chunks, mais **ne note que le chunk central**. Il bénéficie ainsi du contexte narratif sans être biaisé par les autres extraits.

De plus, chaque chunk est évalué **sur tous les critères qu'il contient** (pas seulement le premier détecté), pour éviter le biais du "premier critère".

### 4.5 La Méthode TOPSIS

**TOPSIS** (Technique for Order of Preference by Similarity to Ideal Solution) est une méthode MCDM développée par Hwang & Yoon (1981). Elle repose sur le principe suivant :

> *"L'alternative optimale est celle qui est la plus proche de la solution idéale (A+) et la plus éloignée de la solution anti-idéale (A-)."*

**Étapes :**

1. **Normalisation vectorielle :** \( r_{ij} = \frac{x_{ij}}{\sqrt{\sum_i x_{ij}^2}} \)
2. **Pondération :** \( v_{ij} = w_j \cdot r_{ij} \)
3. **Solutions idéales :** Pour chaque critère, déterminer le meilleur (A+) et le pire (A-).
   - Critère "bénéfice" : A+ = max, A- = min
   - Critère "coût" : A+ = min, A- = max
4. **Distances euclidiennes :** \( D_i^+ = \sqrt{\sum_j (v_{ij} - A_j^+)^2} \) et \( D_i^- = \sqrt{\sum_j (v_{ij} - A_j^-)^2} \)
5. **Coefficient de proximité :** \( CC_i = \frac{D_i^-}{D_i^+ + D_i^-} \)
6. **Classement :** Trier par CC décroissant (1 = meilleur).

### 4.6 L'Analyse de Sensibilité

Le classement TOPSIS dépend des **poids** attribués aux critères. Pour vérifier la robustesse du classement, on teste **4 scénarios de pondération** :

| Scénario | Financier | ESG |
| :--- | :--- | :--- |
| 1. Financier dominant | 80% | 20% |
| 2. Équilibré | 50% | 50% |
| 3. ESG dominant | 20% | 80% |
| 4. Égalitaire | 12.5% par critère | 12.5% par critère |

Si le classement reste stable entre les scénarios, il est **robuste**. S'il change, cela signifie que les priorités de l'évaluateur influencent fortement le résultat.

---

## 5. Explication Détaillée des Scripts

### 5.1 `src/pdf_extraction.py` — Extraction et Chunking

**Rôle :** Lire les PDF, extraire le texte page par page, et découper en chunks sémantiques avec Context Header.

**Entrées :** `data/raw/{Entreprise}/*.pdf`
**Sorties :** `data/processed/chunks_bruts.csv`

**Fonctions clés :**
- `extract_text_with_pages()` : Utilise PyMuPDF (`fitz`) pour extraire le texte page par page.
- `clean_text()` : Nettoie les sauts de ligne multiples et les espaces.
- `chunk_with_context()` : Utilise `RecursiveCharacterTextSplitter` avec `chunk_size=1400` et `overlap=200`, puis ajoute le header de contexte.

### 5.2 `src/filtering.py` — Filtrage des Chunks

**Rôle :** Réduire le nombre de chunks en éliminant le bruit (tableaux, répétitions, chunks non pertinents).

**Entrées :** `chunks_bruts.csv`
**Sorties :** `chunks_filtres.csv`

**Fonctions clés :**
- `basic_filter()` : Longueur minimale, ratio alphabétique, anti-tableaux.
- `keyword_density_filter()` : Minimum 3 mots-clés distincts (dictionnaire `KEYWORDS_STRICTS`).
- `aggressive_deduplication()` : TF-IDF + similarité cosinus (seuil 0.75).
- `limit_per_company()` : Maximum 10 chunks par entreprise (garde les plus denses).

### 5.3 `src/llm_scoring.py` — Scoring par LLM

**Rôle :** Envoyer chaque chunk à un LLM pour obtenir un score de 1 à 10 par critère ESG.

**Entrées :** `chunks_filtres.csv`
**Sorties :** `chunks_scored.csv`

**Fonctions clés :**
- `get_window_text()` : Construit la fenêtre de 3 chunks (précédent, cible, suivant).
- `build_prompt()` : Construit le prompt avec instructions strictes (JSON, non-pertinence, justification).
- `score_chunk()` : Appel API Groq avec gestion des erreurs et retry.
- `main()` : Boucle sur chaque chunk et chaque critère détecté, avec sauvegarde incrémentale.

### 5.4 `src/aggregation.py` — Agrégation des Scores

**Rôle :** Calculer la moyenne des scores par entreprise et par critère.

**Entrées :** `chunks_scored.csv`
**Sorties :** `scores_agreges.csv` (pivot) et `scores_agreges_detaille.csv`

**Fonctions clés :**
- Filtre les chunks non pertinents (`Pertinent == True`).
- Groupe par `(Entreprise, Critere_Evalue)` et calcule la moyenne, médiane, min, max.
- Pivot en tableau `Entreprise x Critère`.
- Imputation des valeurs manquantes par la moyenne sectorielle.

### 5.5 `src/financial_preprocessing.py` — Prétraitement Financier

**Rôle :** Sélectionner les critères financiers pertinents, gérer les NaN, et normaliser.

**Entrées :** `data/raw/structured_data_donnees_financieres.csv`
**Sorties :** `financial_selected.csv` et `financial_normalized.csv`

**Fonctions clés :**
- `select_latest_year()` : Garde la dernière année fiscale par entreprise.
- `handle_missing_values()` : Imputation par la médiane sectorielle.
- `vector_normalization()` : Normalisation vectorielle (formule TOPSIS).

### 5.6 `src/merge_data.py` — Fusion des Données

**Rôle :** Fusionner les données financières normalisées et les scores ESG.

**Entrées :** `financial_normalized.csv` + `scores_agreges.csv`
**Sorties :** `matrice_mcdm_finale.csv`

**Fonctions clés :**
- `clean_numeric_column()` : Gère les virgules décimales (`5,98` → `5.98`).
- `load_and_clean_csv()` : Détection automatique du séparateur (`sep=None`).
- `name_mapping` : Harmonise les noms d'entreprises (ex: `TOTAL` → `TotalEnergies`).

### 5.7 `src/topsis_mcdm.py` — Implémentation TOPSIS

**Rôle :** Calculer le classement final via TOPSIS.

**Entrées :** `matrice_mcdm_finale.csv`
**Sorties :** `topsis_resultats.csv` + 3 graphiques (`topsis_classement.png`, `topsis_scatter.png`, `topsis_heatmap.png`)

**Fonctions clés :**
- `step2_normalize()` : Normalisation vectorielle.
- `step3_weighted()` : Application des poids (`WEIGHTS`).
- `step4_ideal_solutions()` : Calcul de A+ et A- (gestion benefit/cost).
- `step5_distances()` : Distances euclidiennes D+ et D-.
- `step6_closeness()` : Calcul du coefficient CC et classement.

### 5.8 `src/sensitivity_analysis.py` — Analyse de Sensibilité

**Rôle :** Tester 4 scénarios de pondération et vérifier la robustesse du classement.

**Entrées :** `matrice_mcdm_finale.csv`
**Sorties :** `topsis_sensibilite.csv` + 3 graphiques (`sensibilite_scores.png`, `sensibilite_rangs.png`, `sensibilite_evolution.png`)

**Fonctions clés :**
- `topsis()` : Version paramétrable du TOPSIS (prend les poids en argument).
- `main()` : Boucle sur les 4 scénarios, génère les graphiques comparatifs et la synthèse de stabilité.

### 5.9 `app/streamlit_app.py` — Interface Interactive

**Rôle :** Application web Streamlit qui permet de lancer le pipeline en temps réel et de visualiser les résultats.

**Fonctionnalités :**
- Sidebar avec boutons pour lancer chaque étape du pipeline.
- Logs en temps réel (redirection de `sys.stdout`).
- Boutons de téléchargement individuel et groupé (ZIP).
- 3 onglets : Logs, Résultats, À propos.
- Design personnalisé avec image de fond.

---

## 6. Défis Rencontrés et Solutions

### 6.1 Défi Majeur : Limitation des Tokens LLM

**Problème :** Nous avons utilisé une **clé API Groq gratuite** (tier de test), qui impose une limite stricte de tokens par minute et par jour. Avec 2600 chunks bruts et 4 entreprises, le volume total de texte représentait **plusieurs millions de tokens**, largement au-delà de la limite gratuite.

**Impact :** Impossible de scorer l'intégralité des rapports. Il fallait réduire drastiquement le volume de données non structurées traitées.

**Solutions mises en place :**

1. **Filtrage agressif :** Passage de 2600 chunks à ~140 chunks via :
   - Filtre de densité (minimum 3 mots-clés distincts par chunk).
   - Déduplication TF-IDF (seuil 0.75).
   - Limitation à 10 chunks maximum par entreprise.

2. **Windowed Scoring optimisé :** Fenêtre de 3 chunks (au lieu de 5 ou 7) pour limiter le nombre de tokens par appel.

3. **Boucle multi-critères :** Au lieu d'évaluer chaque chunk sur tous les critères (ce qui multiplierait les appels par 3), on évalue chaque chunk uniquement sur les critères qu'il contient réellement.

4. **Sauvegarde incrémentale :** Sauvegarde tous les 5 appels pour éviter de perdre les résultats en cas de rate limit.

**Conséquence sur les résultats :** Le nombre réduit de chunks (10 par entreprise) limite la représentativité des scores ESG. Certains critères (notamment la Gouvernance) sont sous-représentés dans les rapports annuels classiques, ce qui a nécessité l'ajout de rapports de gouvernance dédiés (voir section 6.3).

**Perspective d'amélioration :** Avec une clé API payante (ou un modèle open-source hébergé localement comme Llama 3.1 70B), il serait possible de traiter l'intégralité des rapports (2600 chunks) et d'obtenir des scores ESG beaucoup plus robustes.

### 6.2 Défi : Qualité du Chunking

**Problème :** Le chunking naïf (par taille fixe) coupait les phrases en deux, ce qui perturbait le LLM (il ne comprenait pas le sens complet).

**Solution :** Passage à `RecursiveCharacterTextSplitter` (découpage sémantique) + Context Header + Windowed Scoring. Voir section 4.1, 4.2 et 4.4.

### 6.3 Défi : Manque de Données sur la Gouvernance

**Problème :** Les rapports annuels classiques contiennent peu d'informations détaillées sur la gouvernance (composition du conseil, comités, éthique). Le LLM avait du mal à scorer ce critère.

**Solution :** Ajout de **rapports de gouvernance dédiés** pour chaque entreprise :
- Shell : Section "Governance" du Annual Report.
- Eni : "Relazione sul Governo Societario".
- TotalEnergies : "Rapport sur le gouvernement d'entreprise" (Chapitre 4).
- Saudi Aramco : "Our Governance" (rapport séparé).

### 6.4 Défi : Format des Données

**Problème :** Les CSV générés par le LLM contenaient des virgules décimales (`5,98`) qui étaient mal interprétées par Pandas (concaténation en `598`).

**Solution :** Utilisation de `sep=None` (détection automatique du séparateur) et `decimal=","` dans `pd.read_csv()`, plus une fonction `clean_numeric_column()` pour nettoyer les valeurs.

### 6.5 Défi : Noms d'Entreprises Incohérents

**Problème :** Les noms d'entreprises différaient entre les fichiers financiers et ESG (`TOTAL` vs `TotalEnergies`, `Saudi Aramco` vs `Aramco`).

**Solution :** Dictionnaire `name_mapping` dans `merge_data.py` pour harmoniser les noms avant le merge.

---

## 7. Résultats et Interprétation

> **Note :** Les résultats ci-dessous sont des **exemples illustratifs** destinés à montrer comment le pipeline produit ses sorties. Ils seront remplacés par les résultats réels après exécution complète.

### 7.1 Classement Final TOPSIS

Exemple de sortie générée par `src/topsis_mcdm.py` :

| Rang | Entreprise | Score CC |
| :--- | :--- | :--- |
| 1 | TotalEnergies | 0.642 |
| 2 | Eni | 0.589 |
| 3 | Shell | 0.514 |
| 4 | Saudi Aramco | 0.412 |

**Lecture :** Le coefficient de proximité (CC) varie entre 0 et 1. Plus il est proche de 1, plus l'entreprise est proche de la solution idéale (meilleure performance combinée financière + ESG).

### 7.2 Analyse de Sensibilité

Exemple de sortie générée par `src/sensitivity_analysis.py` :

| Entreprise | Scénario 1 (Financier) | Scénario 2 (Équilibré) | Scénario 3 (ESG) | Scénario 4 (Égalitaire) |
| :--- | :--- | :--- | :--- | :--- |
| TotalEnergies | 2 | 1 | 1 | 1 |
| Eni | 3 | 3 | 2 | 2 |
| Shell | 1 | 2 | 3 | 3 |
| Saudi Aramco | 4 | 4 | 4 | 4 |

**Lecture :**
- **Saudi Aramco** reste dernier dans tous les scénarios → performance globale faible, quelle que soit la pondération.
- **TotalEnergies** gagne une place lorsque les poids ESG augmentent → sa performance extra-financière est sous-estimée par une approche purement financière.
- **Shell** perd des places lorsque les poids ESG augmentent → sa performance financière masque des faiblesses en durabilité.

### 7.3 Interprétation

L'approche hybride MCDM-LLM permet de mettre en évidence des **entreprises dont la performance financière masque des faiblesses ESG** (ou inversement). C'est tout l'intérêt de combiner les deux sources de données :

- Une entreprise très rentable mais peu engagée dans la transition énergétique sera **pénalisée** par le modèle hybride, alors qu'elle serait classée première par une analyse purement financière.
- À l'inverse, une entreprise moins rentable mais avec une stratégie RSE ambitieuse **gagnera des places** lorsque les critères ESG sont pris en compte.

Cette analyse confirme l'intérêt de l'approche hybride : **le classement final dépend fortement des priorités de l'évaluateur**, ce qui justifie une réflexion explicite sur la pondération des critères (d'où l'analyse de sensibilité).

---

## 8. Structure du Dépôt

```text
.
├── data/
│   ├── raw/                          # PDFs des rapports + CSV financier brut
│   │   ├── Shell/
│   │   ├── Eni/
│   │   ├── TotalEnergies/
│   │   ├── Aramco/
│   │   └── structured_data_donnees_financieres.csv
│   └── processed/                    # Fichiers générés par le pipeline
│       ├── chunks_bruts.csv
│       ├── chunks_filtres.csv
│       ├── chunks_scored.csv
│       ├── scores_agreges.csv
│       ├── financial_selected.csv
│       ├── financial_normalized.csv
│       ├── matrice_mcdm_finale.csv
│       ├── topsis_resultats.csv
│       ├── topsis_sensibilite.csv
│       └── figures/                  # Graphiques générés
│           ├── topsis_classement.png
│           ├── topsis_scatter.png
│           ├── topsis_heatmap.png
│           ├── sensibilite_scores.png
│           ├── sensibilite_rangs.png
│           └── sensibilite_evolution.png
├── src/                              # Scripts Python du pipeline
│   ├── __init__.py
│   ├── pdf_extraction.py
│   ├── filtering.py
│   ├── llm_scoring.py
│   ├── aggregation.py
│   ├── financial_preprocessing.py
│   ├── merge_data.py
│   ├── topsis_mcdm.py
│   └── sensitivity_analysis.py
├── app/
│   ├── streamlit_app.py              # Interface interactive
│   └── background.jpg                # Image de fond (optionnelle)
├── .env.example                      # Modèle de variables d'environnement
├── .gitignore
├── requirements.txt
└── README.md
