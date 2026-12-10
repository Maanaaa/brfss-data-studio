# Déclin cognitif subjectif chez les adultes de 45 ans et plus

**Facteurs protecteurs et comorbidités associées, à partir de l'enquête CDC BRFSS 2024**

Application d'analyse et de visualisation de données réalisée dans le cadre de la SAÉ 501DW-1 *Concevoir une application d'analyse et de visualisation de données avec un framework Python*.

## Sommaire

- [Installation](#installation)
  - [Avec Docker](#avec-docker)
  - [En local](#en-local)
- [Problématique](#problématique)
- [Les données](#les-données)
  - [Source](#source)
  - [Périmètre retenu](#périmètre-retenu)
  - [Nettoyage](#nettoyage)
- [Technologies](#technologies)
  - [Préparation des données](#préparation-des-données)
- [Benchmark : choix du moteur de traitement](#benchmark--choix-du-moteur-de-traitement)

## Installation

> 🚧 Section à compléter.

### Avec Docker

<!-- À compléter : récupération de l'image Docker, commande de lancement, port, lien vers l'application en ligne. -->

### En local

<!-- À compléter : prérequis (version de Python), clonage du dépôt, environnement virtuel, installation des dépendances, lancement de Streamlit. -->

## Problématique

> Chez les adultes américains âgés de 45 ans et plus, dans quelle mesure l'activité physique et le niveau d'études (réserve cognitive) atténuent-ils la prévalence du déclin cognitif et de la perte d'autonomie, par comparaison avec le poids des maladies cardio-métaboliques, de la dépression et des déficits sensoriels, à âge égal ?

L'idée est de mettre face à face deux familles de facteurs :

- **des leviers protecteurs** sur lesquels on peut agir : l'activité physique, et le niveau d'études, qui sert d'indicateur de « réserve cognitive » ;
- **des facteurs aggravants** : les maladies cardio-métaboliques (AVC, diabète, maladie coronarienne), la dépression et les déficits sensoriels (audition, vue).

L'âge étant le premier facteur de déclin cognitif, toutes les comparaisons se font **à âge égal**.

## Les données

### Source

[Behavioral Risk Factor Surveillance System (BRFSS) 2024](https://www.cdc.gov/brfss/annual_data/annual_2024.html), l'enquête nationale de santé menée chaque année par le CDC (Centers for Disease Control and Prevention) :

- enquête téléphonique (fixe et mobile) auprès d'adultes de 18 ans et plus, dans les 50 États, le District of Columbia et certains territoires ;
- données déclaratives sur les habitudes de vie, les antécédents médicaux et l'accès aux soins ;
- **457 670 répondants × 301 variables**, fournis au format SAS Transport (`.XPT`, 1,1 Go).

### Périmètre retenu

L'analyse porte sur **14 variables**, organisées en quatre groupes :

| Groupe | Nb | Contenu |
|---|---|---|
| Cibles | 3 | Troubles de la mémoire qui s'aggravent, gêne dans les tâches du quotidien qui en découle, et fait d'en avoir parlé à un professionnel de santé |
| Facteurs protecteurs | 2 | Activité physique de loisir, niveau d'études |
| Comorbidités | 6 | AVC, diabète, maladie coronarienne, dépression, surdité, cécité |
| Contrôle et pondération | 3 | Tranche d'âge, État, poids d'échantillonnage |

Les variables cibles viennent du module optionnel *Cognitive Decline*. Ce module n'est posé qu'aux 45 ans et plus, et seulement dans les États qui l'ont choisi, soit **environ 79 000 répondants**. La variable État sert justement à isoler ces États.

### Nettoyage

- **Exclusion des non-réponses** : les codes « Ne sait pas » (7), « Refus » (9) et les valeurs vides sont retirés, variable par variable.
- **Exclusion des cas hors sujet** : moins de 45 ans, âge inconnu, diabète gestationnel (qui n'est pas un diabète chronique).
- **Questions conditionnelles** : la gêne au quotidien et la consultation d'un professionnel ne sont posées qu'aux personnes qui déclarent des troubles de la mémoire. Ces deux variables sont donc analysées uniquement sur cette sous-population.
- **Pondération** : toutes les prévalences, les intervalles de confiance à 95 %, les tests du χ² et les V de Cramér sont calculés avec le poids d'échantillonnage final du BRFSS. C'est ce poids qui rend les résultats représentatifs de la population américaine, et non du seul échantillon interrogé.

## Technologies

| Outil | Rôle |
|---|---|
| **Python** | Langage du projet |
| **Streamlit** | Framework de l'application web |
| **pyreadstat** | Lecture fidèle du fichier SAS `.XPT` (voir ci-dessous) |
| **Parquet** | Format de stockage des données nettoyées |
| **Dask** | Moteur de traitement : filtrage, agrégations |
| **Docker** | Image de l'application, pour la faire tourner à l'identique en local et sur un VPS |
| **Git / GitHub** | Versionnage |

### Préparation des données

Le fichier source est au format SAS Transport, illisible directement par la plupart des outils. Deux scripts, dans [docs/utils/](docs/utils/), servent à le préparer :

- [transform-to-csv.py](docs/utils/transform-to-csv.py) convertit le `.XPT` en CSV **sans aucune perte**. La conversion a été vérifiée valeur par valeur sur les 457 670 × 301 cellules. La lecture passe par `pyreadstat` et non par `pandas.read_sas` : lors des tests, ce dernier transformait des `0` en `5.4e-79` (erreur de conversion des flottants IBM du format SAS).
- [export-variables.py](docs/utils/export-variables.py) extrait du codebook officiel un dictionnaire des 297 variables documentées : intitulé, question posée, signification de chaque code et fréquences. Ce dictionnaire a servi à choisir les 14 variables de l'étude.

Le détail d'utilisation est dans le [README des utils](docs/utils/readme.md).

## Benchmark : choix du moteur de traitement

Avant d'écrire l'application, j'ai comparé quatre combinaisons moteur / format sur un même traitement : lecture des 14 variables, puis filtrage et agrégation (`groupby`). Le test a été fait sur 100 000, 250 000 et 457 670 lignes.

![Benchmark des moteurs et formats de stockage](docs/benchmark_data_model.png)

| Moteur (format) | Temps sur le dataset complet |
|---|---|
| pandas (CSV) | 0,435 s |
| pandas (Parquet) | 0,110 s |
| **Dask (Parquet)** | **0,093 s** |
| cuDF (Parquet, GPU) | 0,054 s |

**Ce que montre le benchmark :**

- **Parquet plutôt que CSV.** Avec pandas, passer du CSV au Parquet divise le temps total par 4 (0,435 s → 0,110 s). Presque tout le gain vient de la lecture disque : Parquet est un format binaire et colonnaire, qui ne lit que les colonnes demandées.
- **Les courbes ne montent pas toutes de la même façon.** pandas (CSV) grandit fortement avec le nombre de lignes, alors que Dask reste presque plat. Sur les petits volumes, Dask est un peu plus lent (environ 0,08 s dès 100 000 lignes) : c'est le coût fixe de son planificateur de tâches. Ce coût devient vite négligeable quand le volume augmente.
- **Dask « lit » en quelques millisecondes**, parce qu'il est paresseux : il ne lit vraiment les données qu'au moment du calcul. Sa lecture disque est donc comptée dans la barre « Filtrage + GroupBy ».
- **cuDF est le plus rapide**, mais il exige une carte graphique NVIDIA avec CUDA.

**Choix retenu : Dask + Parquet.** cuDF est écarté, car je ne dispose d'aucun GPU NVIDIA : ni sur mon MacBook Air M2 (puce Apple), ni sur le VPS qui hébergera l'application. Dask est la solution la plus rapide **sur CPU**, il tourne de la même façon sur les deux machines, et il garde une marge si le volume de données augmente (plusieurs années du BRFSS, par exemple).
