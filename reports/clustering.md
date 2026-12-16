# Clustering des quartiers du Grand Tunis par prix au m²

## 1. Objectif

Regrouper les quartiers du Grand Tunis en zones de prix homogènes, à partir du prix au m² des appartements. On compare ensuite le résultat aux zones données en exemple dans la description du dataset.

- **Code :** `notebooks/clustering.ipynb`
- **Données en entrée :** `data/processed/tunis_areas.csv`
- **Résultat :** `data/processed/tunis_areas_clustered.csv`

## 2. Données

Le fichier contient 57 quartiers et 9 colonnes : nom, gouvernorat, secteur, prix minimum, maximum et moyen au m², standing, latitude et longitude.

| Constat                                                   | Décision                                                 |
| --------------------------------------------------------- | -------------------------------------------------------- |
| Aucun quartier en double                                  | Rien à supprimer                                         |
| Latitude et longitude vides pour 46 quartiers sur 57      | Variables non utilisées                                  |
| Prix identiques pour tous les quartiers d'un même secteur | Clustering sur les 23 secteurs, pas sur les 57 quartiers |
| Prix moyen = (minimum + maximum) / 2                      | Variable redondante, non utilisée                        |

Garder les 57 lignes aurait donné plus de poids aux secteurs qui ont beaucoup de quartiers, comme El Mourouj (6 quartiers), sans apporter d'information.

## 3. Préparation

1. Garder une ligne par secteur.
2. Choisir deux variables : `prix_min_m2` et `prix_max_m2`.
3. Standardiser : z = (x − moyenne) / écart-type. Les deux variables ont ainsi le même poids dans le calcul des distances.

## 4. Choix du nombre de clusters

![Méthode du coude et score de silhouette](figures/clustering_choix_k.png)

| k     | Inertie  | Silhouette (à maximiser) | Davies-Bouldin (à minimiser) | Calinski-Harabasz (à maximiser) |
| ----- | -------- | ------------------------ | ---------------------------- | ------------------------------- |
| 2     | 15,87    | 0,526                    | 0,665                        | 39,9                            |
| 3     | 7,34     | 0,519                    | 0,581                        | 52,6                            |
| **4** | **3,56** | **0,563**                | **0,527**                    | **75,4**                        |
| 5     | 2,70     | 0,526                    | 0,656                        | 72,2                            |
| 6     | 1,97     | 0,503                    | 0,556                        | 76,0                            |

Nous avons retenu **k = 4** :

- la silhouette est la plus élevée et l'indice de Davies-Bouldin le plus faible ;
- le coude montre que l'inertie diminue peu après k = 4 ;
- l'indice de Calinski-Harabasz est légèrement plus élevé pour k = 6 (76,0 contre 75,4), mais cet écart est très faible et k = 6 a la silhouette la plus basse.

## 5. Modèles

- **K-Means (modèle principal) :** place 4 centres, affecte chaque secteur au centre le plus proche, puis recalcule les centres jusqu'à stabilisation. On lance 50 initialisations (`n_init=50`) et on garde la meilleure.
- **CAH avec la méthode de Ward (comparaison) :** part de 23 groupes d'un seul secteur et fusionne à chaque étape les deux groupes dont l'union augmente le moins la variance interne.

## 6. Résultats

![Clusters obtenus avec K-Means](figures/clustering_kmeans.png)

| Cluster | Zone                      | Secteurs | Quartiers | Prix moyen (DT/m²) | Exemples                              |
| ------- | ------------------------- | -------- | --------- | ------------------ | ------------------------------------- |
| 0       | Économique                | 5        | 13        | 1 600 – 1 850      | Ettadhamen, Sidi Hassine, Tebourba    |
| 1       | Accessible                | 9        | 22        | 2 250 – 3 050      | El Mourouj, Le Bardo, La Manouba      |
| 2       | Intermédiaire / dynamique | 6        | 15        | 3 200 – 3 750      | Ennasr, La Soukra, L'Aouina           |
| 3       | Haut standing / littoral  | 3        | 7         | 4 750 – 5 150      | La Marsa, Carthage, Les Berges du Lac |

![Prix par secteur](figures/clustering_prix_par_secteur.png)

Les tranches de prix moyen des quatre zones ne se chevauchent pas.

## 7. Validation

**Comparaison avec la CAH**

![Dendrogramme](figures/clustering_dendrogramme.png)

Les deux méthodes donnent exactement les mêmes groupes : accord sur 23 secteurs sur 23 (ARI = 1).

**Comparaison avec la description du dataset**

La description donne un exemple à trois zones : accessible, intermédiaire et haut standing. 11 des 13 quartiers cités sont dans la zone attendue. Les deux exceptions sont :

- **Aïn Zaghouan**, décrit comme haut standing, mais qui a les mêmes prix que L'Aouina dans le fichier ;
- **Boumhel**, décrit comme intermédiaire, mais classé accessible.

La zone économique ne figure pas dans cet exemple : le prix le plus bas qui y est cité est d'environ 2 360 DT/m², alors que 13 quartiers du fichier ont un prix moyen inférieur ou égal à 1 850 DT/m².

## 8. Limites

- Il n'y a que 23 observations distinctes : les indices donnent une indication, pas une preuve.
- Deux secteurs sont à la frontière entre deux zones : El Mourouj (proche de l'économique) et Boumhel / Ezzahra (proche de l'intermédiaire).
- Les prix minimum et maximum sont très corrélés : les clusters reflètent surtout un niveau de prix.
- Le cluster décrit la zone, pas la gamme de chaque appartement. Deux appartements d'une même zone peuvent avoir des prix très différents.
- Les zones sont construites à partir de prix. Si ces prix viennent des annonces à prédire en Partie 2, utiliser le cluster comme variable causerait une fuite de données. La source des prix doit être vérifiée avant.

## 9. Conclusion

Le prix au m² permet de distinguer quatre zones dans le Grand Tunis. Ce découpage est soutenu par la silhouette, l'indice de Davies-Bouldin et la CAH. En Partie 2, la zone pourra compléter les caractéristiques de l'appartement (surface, nombre de pièces), sous réserve de vérifier la source des prix.

## Reproduire les résultats

Depuis la racine du projet, avec l'environnement virtuel activé :

```bash
python -m pip install -r requirements.txt jupyter
jupyter notebook notebooks/clustering.ipynb
```

Puis exécuter toutes les cellules. Les figures sont enregistrées dans `reports/figures/`.
