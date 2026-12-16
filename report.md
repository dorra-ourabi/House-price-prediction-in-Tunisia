# Brief de rédaction — projet de prix immobiliers du Grand Tunis

## Mission pour l’agent rédacteur

Rédiger un rapport de projet en français, clair et vérifiable, à partir des
notebooks, fichiers de données et figures cités ci-dessous. Le rapport doit
présenter le problème, la collecte, les deux jeux de données, les décisions de
nettoyage, les résultats et les annotations des figures, puis justifier une
seconde partie consacrée à la prédiction.

Ce fichier est un dossier de préparation, pas un résultat de modélisation.
Séparer explicitement ce qui a déjà été réalisé de ce qui reste à faire.
Recalculer ou revérifier les chiffres si les notebooks ou les exports ont
changé depuis leur dernière exécution.

## 1. Problème et périmètre

Le projet vise à estimer le **prix demandé** d’un appartement à vendre dans le
Grand Tunis à partir d’annonces immobilières. Ce sont des prix affichés dans
des annonces, pas des prix de transactions notariales ou de ventes conclues.
Le périmètre de nettoyage comprend les annonces résidentielles à vendre situées
dans les gouvernorats de Tunis, Ariana, Ben Arous et Manouba.

L’objectif est double :

1. construire un jeu d’annonces cohérent, traçable et documenté ;
2. dans une seconde partie encore à réaliser, entraîner et évaluer un modèle
   de régression pour prédire le prix d’une annonce à partir de ses
   caractéristiques et de sa localisation.

## 2. Collecte des annonces — première source de données

### Outil et architecture

Le code de collecte est dans `agent_web_scraper/scraper_agent/`. Il s’agit
d’une application séparée construite avec le **Google Agent Development Kit
(ADK)**, et non du package ML sous `src/`.

- `agent.py` configure l’agent ADK, utilise le modèle
  `gemini-3.1-flash-lite`, charge la compétence locale
  `scrapling-official` et connecte l’agent au serveur **Scrapling MCP** via
  stdio.
- La compétence fournit à l’agent les consignes et références d’usage de
  Scrapling.
- `prompts.md` contient les demandes d’extraction et les pages ciblées.
- `save_raw_listing.py` ajoute les enregistrements à
  `data/raw/grand_tunis_raw.jsonl`, au format JSON Lines.

Les demandes d’extraction indiquent de conserver le texte brut (prix, surface,
type, pièces, localisation et URL quand elle est disponible), sans normaliser
ni nettoyer les valeurs lors du scraping. Cette séparation préserve la source
pour audit et permet de refaire le nettoyage.

### Sites repérés et limites de traçabilité

Les prompts contiennent des pages de **Tecnocasa**, **Mubawab** et **Tayara**
(notamment des pages d’annonces de vente à Ariana, Ben Arous, Manouba et Tunis).
L’audit de la colonne `url` dans le JSONL actuel retrouve aussi des URL
**Expat.com** et **Holprop**. Parmi les URL non vides, les domaines comptés
sont : Mubawab (64), Holprop (42), Expat.com (20) et Tecnocasa (12) ; 30
autres enregistrements ont une URL vide. Ces nombres comptent les URL
effectivement présentes, pas nécessairement toutes les annonces collectées par
site.

**Ne pas affirmer que des annonces Tayara figurent effectivement dans l’export
final sans preuve** : le site apparaît dans les prompts, mais aucun domaine
Tayara ne ressort dans l’audit des URL actuellement sauvegardées. Une URL
absente ou un schéma de champs (`source_layout`) ne prouve pas l’origine du
site. Le rapport final doit présenter cette limite de provenance et peut
recommander de conserver un champ explicite `source_site` pour les prochains
scrapings.

### Jeu brut

`data/raw/grand_tunis_raw.jsonl` contient 1 562 enregistrements au dernier
contrôle et huit clés possibles : `price`, `title`, `url`, `location`,
`surface_rooms`, `rooms`, `surface`, `type`. Les clés réellement présentes
diffèrent entre enregistrements ; le notebook d’audit recense plusieurs
dispositions de champs. Présenter les données comme une collecte multi-sites
hétérogène, pas comme un tableau déjà normalisé.

## 3. Deuxième jeu de données : références par zone

Les fichiers actuels sont :

- `data/processed/data_clustering/tunis_areas.csv`
- `data/processed/data_clustering/tunis_areas_clustered.csv`

Le tableau contient 57 quartiers, rattachés à 23 secteurs, avec des colonnes
de prix minimum, maximum et moyen au m², de positionnement, de gouvernorat et
de coordonnées. Le notebook supprime les répétitions par secteur avant le
clustering, car les prix sont identiques pour les quartiers d’un même secteur.
Les coordonnées sont incomplètes (46 sur 57 sans latitude/longitude dans le
document de clustering) et ne sont pas utilisées par K-Means.

**Clarification à préserver :** la propriétaire du projet précise que cette
seconde source décrit le prix au m² des **lots de terrain**. Cependant,
`reports/clustering.md` décrit actuellement les prix au m² d’appartements.
Les fichiers CSV ne donnent pas une URL source ni une date de référence
clairement vérifiable. Le rapport final doit résoudre cette contradiction avec
la propriétaire et documenter la source, la date, l’unité et la nature exacte
des biens avant de présenter ces valeurs comme des prix de terrain. Ne pas
reprendre sans vérification le texte contradictoire du rapport de clustering
existant.

### Pourquoi conserver ce second jeu

La localisation est une information importante pour l’estimation immobilière.
Cette table fournit un repère de marché spatial distinct des annonces :
elle permet de comparer les niveaux de zones et, après prédiction, de repérer
des résultats qui semblent incohérents avec le positionnement local. Par
exemple, une estimation inhabituellement élevée dans une zone classée
« économique » peut être signalée pour examen.

Si les valeurs concernent bien des lots de terrain, elles ne sont pas une
référence numérique directe pour le prix d’un appartement : le bâti, l’état,
l’âge, la surface et les caractéristiques du logement interviennent aussi.
Utiliser le classement comme contrôle qualitatif ou contexte géographique,
pas comme seuil qui invalide automatiquement une prédiction. Toute utilisation
comme variable d’entrée doit vérifier que la source est indépendante des prix
cibles, suffisamment actuelle et disponible au moment d’une prédiction.

## 4. Méthode de clustering et lecture des figures

Le code est dans `notebooks/clustering/clustering.ipynb`. Il lit 57 quartiers,
retient 23 secteurs distincts et utilise les deux variables
`prix_min_m2` et `prix_max_m2`. Il standardise ces variables avec
`StandardScaler`, puis teste K-Means pour k de 2 à 6. Le notebook retient
k = 4, utilise 50 initialisations et fixe `random_state=42`. Les numéros de
cluster sont ensuite ordonnés selon le prix moyen et transformés en libellés :
Économique, Accessible, Intermédiaire / dynamique et Haut standing / littoral.
Les libellés sont des rangs relatifs issus des prix observés, pas des classes
administratives.

Les scores reportés dans `reports/clustering.md` pour k = 4 sont une silhouette
de 0,563, Davies–Bouldin de 0,527 et Calinski–Harabasz de 75,4. Le rapport
existant indique que la CAH de Ward produit le même partitionnement
(ARI = 1 sur 23 secteurs). Ces chiffres doivent être revérifiés en réexécutant
le notebook avant publication.

Clusters du CSV exporté :

| Classe | Secteurs | Quartiers | Plage des prix moyens au m² indiquée |
|---|---:|---:|---:|
| Économique | 5 | 13 | 1 600–1 850 DT/m² |
| Accessible | 9 | 22 | 2 250–3 050 DT/m² |
| Intermédiaire / dynamique | 6 | 15 | 3 200–3 750 DT/m² |
| Haut standing / littoral | 3 | 7 | 4 750–5 150 DT/m² |

Annoter et expliquer les figures de `reports/figures_of_clustering/` :

1. **`clustering_choix_k.png`** — méthode du coude (inertie) et silhouette
   selon k. La ligne pointillée marque k = 4 ; expliquer le compromis et les
   critères, sans prétendre que le coude seul prouve le choix.
2. **`clustering_kmeans.png`** — un point représente un secteur ; axe x =
   prix minimum, axe y = prix maximum au m² ; la couleur/la forme identifie
   la classe et les croix noires sont les centroïdes. Les axes étant des
   prix, le graphique montre principalement une segmentation par niveau de
   prix.
3. **`clustering_prix_par_secteur.png`** — segment horizontal = minimum à
   maximum du secteur, symbole = prix moyen. Les couleurs reprennent les
   quatre catégories.
4. **`clustering_dendrogramme.png`** — CAH de Ward ; lire les fusions selon
   la distance et la ligne de coupure qui donne quatre groupes. Présenter la
   CAH comme comparaison de stabilité, non comme une seconde source de
   vérité indépendante.

Le rapport de clustering note 11 correspondances sur 13 avec les exemples de
zones de la description d’origine. Ce contrôle ne constitue pas une validation
externe formelle : l’exemple est incomplet et sa provenance doit être citée.
Mentionner aussi que 23 secteurs seulement sont disponibles et que certaines
limites entre classes sont proches.

## 5. Nettoyage des annonces

Les étapes reproductibles sont documentées dans `notebooks/cleaning/`, dans
l’ordre suivant :

1. **`01_audit_raw.ipynb` — audit initial.** Lire les 1 562 lignes sans les
   altérer, inventorier les colonnes, leurs formats, les valeurs manquantes
   réelles, les textes qui représentent des manquants et les formulations
   « prix sur demande ». Le notebook rapporte 293 762 octets pour le fichier
   au moment de son exécution.
2. **`02_standardize.ipynb` — harmonisation.** Interpréter les différentes
   combinaisons de champs, conserver les valeurs sources, convertir les
   marqueurs de non-réponse en manquants, extraire prix/surface/pièces,
   harmoniser les types et normaliser les noms de localisation. Les
   localisations sont structurées par gouvernorat, délégation et quartier ;
   la couverture finale est limitée aux quatre gouvernorats du Grand Tunis.
3. **`03_scope_and_duplicates.ipynb` — périmètre et doublons.** Écarter les
   biens non résidentiels, les locations, les annonces recherchées, les
   annonces hors région, celles dont le but ou la localisation reste trop
   ambiguë et les fiches vides. Dédupliquer les annonces exactes,
   quasi-identiques, compatibles malgré des champs manquants, après
   harmonisation, et publiées sur plusieurs sites. Chaque ligne exclue est
   conservée dans un journal avec sa raison.
4. **`04_outliers_and_missing.ipynb` — contrôles et manquants.**
   - Corriger les conventions d’unité de prix reconnues (prix exprimés en
     milliers ou en millimes) et rendre manquants les placeholders ou valeurs
     jugées implausibles. Les prix de vente ne sont **jamais imputés**.
   - Vérifier les surfaces selon le type ; récupérer, si possible, la surface
     ou les chambres depuis le titre (récupération déterministe).
   - Imputer certaines chambres manquantes à partir de groupes comparables ;
     le fichier final signale ces estimations via `bedrooms_imputed`.
   - Imputer les surfaces restantes à l’aide de médianes hiérarchiques,
     en conservant `surface_imputed` et `surface_method`. Le notebook compare
     également une méthode k-NN par expérience de masquage.
   - Retirer les annonces vides avant imputation pour ne pas fabriquer des
     fiches complètes à partir de rien.
   - Calculer `price_m2 = price_clean / surface_clean` seulement avec un prix
     valide et une surface observée. `price_m2_with_imputed` est une analyse
     de sensibilité séparée.
   - Signaler les valeurs extrêmes de prix au m² dans des groupes de type et
     gouvernorat via un z-score robuste (seuil |z| > 3,5) ; les signaler ne
     signifie pas les supprimer automatiquement.
5. **`05_validation_and_export.ipynb` — contrôles et livraison.** Vérifier
   schéma, domaines de valeurs et cohérence, quantifier l’effet des
   imputations et exporter CSV, Parquet, dictionnaire de données, journal et
   fichier des exclusions.
6. **`06_visualization.ipynb` — synthèse graphique.** Produire les figures
   de nettoyage et d’exploration dans `outputs/`.

### Résultats à rapporter (exports datés du 16 décembre 2026)

Les exports actuels sous `data/processed/data_cleaning/` donnent 1 045 lignes
conservées sur 1 562, soit 517 exclusions. Le journal d’exclusion résume :

- 345 doublons supprimés au total (exact, proche, compatible, inter-sites ou
  révélés après harmonisation) ;
- 55 annonces non résidentielles ;
- 44 locations ;
- 38 annonces hors région ;
- 9 annonces au but incertain ;
- 7 localisations inconnues ;
- 2 annonces recherchées ;
- 17 fiches vides.

Dans le scorecard `outputs/05_quality_scorecard.csv`, comparer les colonnes
baseline brute, finale observée et finale observée + imputée. Les principaux
résultats sont :

- prix utilisable : 80,4 % brut, 82,3 % final ; environ 185 lignes finales
  n’ont pas de prix exploitable ;
- surface observée : 62,7 % final, puis 100 % avec les imputations flaguées ;
- chambres sans estimation statistique : 92,8 % final, puis 100 % avec
  imputation ;
- type final renseigné : 100 % ;
- quartier renseigné : 61,7 % ; les cas moins précis restent représentés au
  niveau délégation/gouvernorat au lieu d’inventer un quartier ;
- doublons exacts : 137 au départ, 0 dans le jeu final ;
- prix hors de la plage de contrôle 30 000–5 000 000 DT : 75 au départ, 0
  après correction/invalidations.

Le fichier final possède 35 colonnes. Il conserve notamment les champs bruts,
les champs nettoyés, les méthodes et indicateurs d’imputation, la localisation,
`price_m2`, les indicateurs d’anomalie et le nombre de doublons fusionnés.
`price_clean` est un prix corrigé mais jamais estimé.

## 6. Guide d’annotation des figures de nettoyage

Les onze figures ci-dessous sont dans `outputs/`. Le rapport final doit les
insérer avec une légende numérotée, expliquer axes/couleurs/symboles, préciser
les effectifs affichés (`n`) et donner une interprétation sans confondre
corrélation et causalité.

| Figure | Ce qu’elle représente / points à expliquer |
|---|---|
| `06_fig01_missing_before_after.png` | Pourcentage de valeurs manquantes brut, final observé et final avec imputation flaguée. La surface observée reste incomplète ; son 0 % final correspond à l’ajout des estimations, pas à une mesure observée. Les chambres passent de 25 % à 7 % de manquants sans estimation, puis 0 % avec estimation ; types de 9 % à 0 %. |
| `06_fig02_waterfall.png` | Déroulé des lignes : 1 562 brutes → 1 045 finales. Les barres intermédiaires indiquent les exclusions non résidentielles, locations/ambiguïtés, hors Grand Tunis, doublons, doublons après harmonisation et annonces vides. Interpréter les diminutions comme décisions de périmètre/qualité, pas comme perte aléatoire. |
| `06_fig03_price_distribution.png` | Histogrammes de prix de vente en DT sur échelle logarithmique : tous biens et familles de types. L’effectif affiché est n=855 après exclusions d’analyse (prix absent ou outlier), médiane générale affichée 350 k DT ; la légende donne les n et médianes par familles. Décrire l’asymétrie et les différences entre types. |
| `06_fig04_price_m2_by_area.png` | Boxplots du prix au m² observé par gouvernorat puis délégation ; afficher n et médianes. Le titre signale un écart d’environ ×2,6 entre quartiers extrêmes. Manouba a peu d’observations (13 au niveau gouvernorat), donc interprétation prudente. |
| `06_fig05_neighborhoods.png` | Barres des quartiers les plus/moins chers selon la médiane observée du prix au m² ; chaque étiquette donne le prix et n. Exemples visibles : Gammarth Supérieur 5 294 DT/m² (n=12), Jardins de Carthage 4 885 (n=89), El Mourouj 5 : 2 056 (n=13). Toujours attirer l’attention sur les petits effectifs. |
| `06_fig06_surface_vs_price.png` | Nuage de points surface/prix total sur échelles logarithmiques ; couleur = chambres et croix = surface imputée. La pente générale est positive. Les colonnes de croix s’expliquent par les imputations médianes répétées. La corrélation Spearman reportée (ρ=0,72) utilise les surfaces observées. |
| `06_fig07_composition.png` | Répartition des chambres et des types. Les barres hachurées distinguent les valeurs imputées ; les pourcentages et n décrivent le déséquilibre de l’échantillon. Le CSV compte 927 appartements (88,7 %), 436 S+2 et 353 S+3. Les catégories rares sont peu robustes. |
| `06_fig08_heatmap_neighborhood_bedrooms.png` | Chaque cellule indique un prix médian total en milliers de DT et son effectif n, pour un quartier et un nombre de chambres. Les cellules vides sont masquées sous le seuil de cinq observations. La couleur code le prix ; éviter de surinterpréter les cases à faible n. |
| `06_fig09_spearman.png` | Matrice des corrélations de rang Spearman (n=519) : prix/surface 0,72 ; prix/chambres 0,42 ; prix/prix au m² 0,57 ; surface/chambres 0,74 ; surface/prix au m² −0,08 ; chambres/prix au m² −0,24. Expliquer l’échelle de −1 à +1 et rappeler que ces associations ne prouvent pas de causalité. |
| `06_fig10_observed_vs_imputed.png` | Comparaison des distributions observées et imputées : surface observée n=655 contre surface imputée n=390 ; chambres observées/titre n=970 contre imputées n=75. La concentration des surfaces autour de quelques médianes est un effet de l’imputation et ne représente pas la dispersion réelle du marché. |
| `06_fig11_outlier_review.png` | Comparaison avant/après des valeurs extrêmes de prix au m² sur échelles log ; les points oranges sont les anomalies conservées après examen. Expliquez qu’un point signalé n’est pas automatiquement supprimé. **À réconcilier avant publication : la figure indique 3 points conservés, alors que le CSV final compte 5 lignes `is_outlier=True`.** Réexécuter le notebook ou annoter la version exacte utilisée. |

## 7. Justification des choix

- **Données brutes immuables :** garder le texte et les valeurs de scraping
  d’origine permet de retracer chaque transformation.
- **Nettoyage explicite et journalisé :** ventes, logements et zone sont
  définis avant l’analyse ; chaque exclusion a une raison.
- **Déduplication multi-sites :** une annonce répliquée ne doit pas compter
  comme plusieurs logements ni peser plusieurs fois dans les statistiques.
- **Récupération déterministe avant estimation :** les valeurs lisibles dans
  le titre peuvent être restaurées sans modèle statistique ; les imputations
  restantes sont marquées distinctement.
- **Pas d’imputation du prix cible :** le prix est la réponse à prédire.
  Inventer les prix manquants fabriquerait des cibles et pourrait fausser
  l’entraînement ou l’évaluation. Les lignes sans prix utilisable ne servent
  pas à l’apprentissage supervisé du prix, mais peuvent être gardées pour
  d’autres analyses.
- **Outliers signalés plutôt que supprimés mécaniquement :** certaines
  annonces atypiques sont réelles ; la revue humaine protège contre une
  suppression automatique de biens valides.
- **Clustering interprétable :** quatre niveaux de zone résument une table
  détaillée pour l’exploration et un contrôle de cohérence géographique ; les
  limites de source/timing restent à documenter.

## 8. Seconde partie à réaliser : prédiction supervisée

Ne pas présenter cette étape comme déjà accomplie. Le code de modèle sous
`src/house_price_tunis/models/`, les fonctions de features et les métriques
sont encore des emplacements de départ ; aucun résultat de modèle ne doit être
inventé.

Plan recommandé :

1. Définir la cible comme `price_clean` (prix demandé corrigé, non imputé) et
   utiliser uniquement les annonces où cette cible est disponible.
2. Sélectionner des entrées utiles disponibles au moment de la prédiction :
   surface, chambres/pièces, type, gouvernorat/délégation/quartier et, après
   validation de provenance, niveau de zone. Garder les marqueurs
   d’imputation si une surface ou un nombre de chambres estimé est utilisé.
3. Séparer entraînement et test avant d’ajuster encodeurs, imputeurs ou autres
   transformations ; éviter toute fuite de cible. Définir la séparation en
   fonction de l’usage visé et vérifier que doublons ou annonces proches ne
   traversent pas les deux partitions.
4. Comparer un baseline simple à plusieurs régressions adaptées aux relations
   non linéaires. Comparer prix brut et, si justifié, cible logarithmique.
5. Évaluer sur des prix réellement observés tenus à l’écart, avec au minimum
   MAE, RMSE et R² ; expliquer les erreurs en DT. Examiner les erreurs par
   gouvernorat/zone et par type, sans utiliser ces mêmes résultats pour
   régler le modèle sur le jeu test.
6. Utiliser la table de zones comme contrôle post-prédiction complémentaire :
   une estimation ou un prix au m² très atypique pour une zone peut être
   signalé pour revue, mais le niveau du terrain ne constitue pas à lui seul
   une vérité terrain pour un appartement.

Le rapport final devra présenter cette seconde partie comme une suite logique
motivée par la forte variation spatiale et les relations observées entre prix,
surface et chambres, tout en rappelant que le clustering et les corrélations
ne constituent pas une évaluation prédictive.

## 9. Points de vérification avant la rédaction finale

- Résoudre la nature de la deuxième source : lots de terrain selon la
  propriétaire, appartements selon `reports/clustering.md`.
- Ajouter/citer la provenance, la date de collecte et la définition exacte du
  prix au m² du tableau de zones.
- Vérifier les sites réellement représentés dans les 1 562 lignes ; distinguer
  pages demandées dans `prompts.md` et données effectivement enregistrées.
- Réconcilier les 3 outliers conservés de la figure avec les 5 indicateurs
  `is_outlier=True` du CSV courant.
- Vérifier les effectifs et médianes des figures contre les exports courants ;
  les figures peuvent provenir d’une exécution antérieure.
- Corriger le libellé potentiellement erroné dans la figure des quartiers.
- Utiliser les chemins réels actuels : les notebooks de nettoyage sont sous
  `notebooks/cleaning/`, le clustering sous `notebooks/clustering/`, les
  exports de nettoyage sous `data/processed/data_cleaning/`, les exports de
  zones sous `data/processed/data_clustering/`, les figures de nettoyage sous
  `outputs/` et les figures de clustering sous
  `reports/figures_of_clustering/`.
- Ne pas publier de secrets ni ouvrir/copier le fichier `.env` du scraper.
