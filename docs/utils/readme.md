# Utils

Scripts de préparation des données BRFSS 2024. Pour les installer, voir l'[Installation](#installation-une-seule-fois) ci-dessous.

## transform-to-csv.py

Convertit un fichier SAS `.XPT` en `.csv`, sans perte de données.

Je l'ai fait pour pouvoir donner mes données à **NotebookLM**, qui ne lit pas le format XPT, et l'utiliser pour les analyser, les comprendre et m'aider à prendre des décisions.

### Installation (une seule fois)

Depuis la racine du projet :

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install pyreadstat pandas pyarrow
```

### Utilisation

```bash
source .venv/bin/activate   # si le venv n'est pas déjà actif
python docs/utils/transform-to-csv.py docs/dataset/LLCP2024.XPT
```

Le CSV est créé à côté du fichier source (ici `docs/dataset/LLCP2024.csv`).

### Ce qu'il faut savoir

- **Rien n'est arrondi ni transformé.** Les nombres gardent leur précision complète, les valeurs manquantes deviennent des cellules vides et les dates SAS restent en valeur brute (nombre de jours depuis 1960).
- **Les libellés de colonnes ne sont pas dans le CSV**, seulement leurs codes (`GENHLTH`, `_STATE`…). Pour savoir à quoi correspond chaque code, voir le codebook `docs/dataset/USCODE24_LLCP_082125.HTML`.
- **Performance :** pour `LLCP2024.XPT` (1,1 Go, 457 670 lignes × 301 colonnes), environ 1 min et 2,3 Go de RAM sur un MacBook Air M2, pour un CSV de 388 Mo.

## export-variables.py

Génère un dictionnaire complet des variables à partir du codebook HTML du BRFSS, pour le donner à une IA et décider quelles variables garder. Il ne dépend d'aucune bibliothèque externe.

```bash
python3 docs/utils/export-variables.py docs/dataset/USCODE24_LLCP_082125.HTML
```

Le script crée `docs/dataset/USCODE24_LLCP_082125-variables.md`, qui contient :

- la liste des sections et le nombre de variables par section ;
- pour chaque variable : son code, son intitulé, sa section, la question exacte posée, son type ;
- le tableau des valeurs possibles : la signification de chaque code (y compris « Don't know », « Refused »…), avec l'effectif, le % et le % pondéré.

## xpt-to-parquet.py

Construit le dataset de l'application : il extrait les 14 variables de l'étude depuis le `.XPT`, garde uniquement la population étudiée et enregistre le résultat en Parquet.

Ce script a été écrit et exécuté sur **Google Colab**. Le Parquet versionné dans le dépôt en est le résultat : inutile de le relancer pour utiliser l'application. Pour le relancer en local :

```bash
cd docs/dataset
python ../utils/xpt-to-parquet.py
```

Le script utilise des chemins relatifs : il faut le lancer depuis `docs/dataset`, où se trouve `LLCP2024.XPT`.

Il crée `docs/dataset/brfss_2024_cognitive_clean.parquet` (**76 715 lignes × 14 colonnes, 0,7 Mo**), en ne gardant que les répondants :

- âgés de 45 ans et plus (`_AGEG5YR` entre 6 et 13) ;
- ayant répondu Oui ou Non à la question sur le déclin cognitif (`CIMEMLO1` égal à 1 ou 2), ce qui retire aussi les États qui n'ont pas posé ce module.

Le script affiche aussi un mini-benchmark : le temps de lecture du `.XPT` complet face à celui du Parquet, et le gain de taille.

Les autres exclusions (codes 7, 9, valeurs vides) ne sont pas faites ici. Elles dépendent de la variable étudiée et sont appliquées au moment de l'analyse.
