"""Create a 500 m OpenStreetMap feature dataset for Tunis Governorate.

Install dependencies with: pip install osmnx geopandas pandas
OpenStreetMap data is © OpenStreetMap contributors and available under ODbL.
"""
import geopandas as gpd
import osmnx as ox
import pandas as pd
from osmnx._errors import InsufficientResponseError
from shapely.geometry import box


BOUNDARY_QUERY = "Gouvernorat de Tunis, Tunisia"
RADIUS = 800  # metres around each named place
BEACH_SEARCH = 5000  # metres; distances are capped at this value
UTM = 32632  # metric CRS covering Tunis
OUTPUT_FILE = "dataset_tunis_quartiers.csv"

PLACES = [
    "Medina", "Bab El Bhar", "Bab Souika", "Sidi El Bechir",
    "El Menzah", "Cité El Khadra", "El Omrane", "El Omrane Supérieur",
    "Ettahrir", "Ezzouhour", "Le Bardo", "Sijoumi",
    "El Ouardia", "Djebel Jelloud", "Hraïria", "Sidi Hassine",
    "La Goulette", "Le Kram", "Carthage", "Sidi Bou Said", "La Marsa",
    "Les Berges du Lac", "Lac 1", "Lac 2", "El Manar", "Montplaisir",
    "Mutuelleville", "Notre Dame", "Lafayette", "Belvédère", "Cité Jardins",
    "Le Passage", "Bab Saadoun", "Bab Jedid", "Halfaouine", "El Hafsia",
    "Ras Tabia", "Montfleury", "Khaznadar", "Ksar Said", "Gammarth",
    "Sidi Daoud", "Jardins de Carthage", "Cité Olympique", "Ibn Sina",
    "Cité Ibn Khaldoun", "Menzah 1", "Menzah 5", "Menzah 6", "Menzah 9",
]

TAGS = {
    "amenity": [
        "clinic", "doctors", "hospital", "bank", "restaurant", "cafe",
        "school", "kindergarten", "university", "embassy",
    ],
    "leisure": ["fitness_centre", "sports_centre", "swimming_pool"],
    "office": True,
    "building": [
        "apartments", "residential", "house", "detached", "villa",
        "commercial", "retail",
    ],
    "shop": ["jewelry", "boutique", "watches", "perfumery", "fashion_accessories"],
}

def column(data, name):
    """Return an OSM tag column, or an empty aligned series if it is absent."""
    if name in data:
        return data[name]
    return pd.Series(index=data.index, dtype="object")


def geocode_places(boundary):
    """Geocode known places, keeping only results inside the governorate."""
    places = []
    for name in PLACES:
        coordinates = ox.geocode(f"{name}, Tunis, Tunisia")
        if coordinates is None:
            print(f"Lieu ignoré : « {name} » n'a pas été trouvé par le géocodeur OSM.")
            continue
        point = gpd.GeoSeries.from_xy(
            [coordinates[1]], [coordinates[0]], crs="EPSG:4326"
        ).to_crs(epsg=UTM).iloc[0]
        if not boundary.covers(point):
            print(f"Lieu ignoré : « {name} » a été géocodé hors du gouvernorat de Tunis.")
            continue
        places.append({"nom_du_lieu": name, "geometry": point})
    if not places:
        raise RuntimeError("Aucun lieu connu n'a été géocodé dans le gouvernorat de Tunis.")
    return gpd.GeoDataFrame(places, geometry="geometry", crs=f"EPSG:{UTM}")


def count_features(features):
    """Count the selected OSM features in one place's search radius."""
    amenity = column(features, "amenity")
    leisure = column(features, "leisure")
    building = column(features, "building")
    shop = column(features, "shop")
    office = column(features, "office")
    operator_type = column(features, "operator:type")
    names = column(features, "name").fillna("").astype(str)
    private = (operator_type == "private") | names.str.contains(
        "priv|خاص", case=False, regex=True
    )
    school = amenity.isin(["school", "kindergarten"])

    return {
        "nb_cliniques": int(amenity.isin(["clinic", "doctors", "hospital"]).sum()),
        "nb_banques": int(amenity.eq("bank").sum()),
        "nb_restaurants": int(amenity.eq("restaurant").sum()),
        "nb_cafes": int(amenity.eq("cafe").sum()),
        "nb_salles_sport": int(leisure.isin(["fitness_centre", "sports_centre"]).sum()),
        "nb_ecoles_privees": int((school & private).sum()),
        "nb_entreprises": int(office.notna().sum()),
        "nb_piscines": int(leisure.eq("swimming_pool").sum()),
        "nb_batiments_residentiels": int(
            building.isin(["apartments", "residential", "house", "detached", "villa"]).sum()
        ),
        "nb_villas": int(building.isin(["detached", "house", "villa"]).sum()),
        "nb_ambassades": int((amenity.eq("embassy") | office.eq("diplomatic")).sum()),
        "nb_boutiques_luxe": int(
            shop.isin(["jewelry", "boutique", "watches", "perfumery", "fashion_accessories"]).sum()
        ),
    }


def main():
    print(f"Récupération de la limite OSM : {BOUNDARY_QUERY}")
    boundary_gdf = ox.geocode_to_gdf(BOUNDARY_QUERY)
    if boundary_gdf.empty:
        raise RuntimeError(f"Aucune limite géographique trouvée pour « {BOUNDARY_QUERY} ».")

    boundary_gdf = boundary_gdf.to_crs(epsg=UTM)
    boundary = boundary_gdf.geometry.union_all()
    print(f"Géocodage de {len(PLACES)} lieux connus...")
    places = geocode_places(boundary)
    print(f"{len(places)} lieux retenus.")

    min_x, min_y, max_x, max_y = boundary.bounds
    beach_search_polygon = (
        gpd.GeoSeries(
            [
                box(
                    min_x - BEACH_SEARCH,
                    min_y - BEACH_SEARCH,
                    max_x + BEACH_SEARCH,
                    max_y + BEACH_SEARCH,
                )
            ],
            crs=f"EPSG:{UTM}",
        )
        .to_crs(epsg=4326)
        .iloc[0]
    )
    print("Récupération des plages cartographiées...")
    try:
        beaches = ox.features_from_polygon(beach_search_polygon, tags={"natural": "beach"})
    except InsufficientResponseError:
        print("Aucune plage cartographiée dans la zone de recherche.")
        beach_geometries = None
    else:
        beaches = beaches.to_crs(epsg=UTM)
        beach_geometries = beaches.geometry

    rows = []
    for index, place in enumerate(places.itertuples(), start=1):
        point = place.geometry
        point_wgs84 = (
            gpd.GeoSeries([point], crs=f"EPSG:{UTM}")
            .to_crs(epsg=4326)
            .iloc[0]
        )
        print(f"Récupération des objets OSM pour {place.nom_du_lieu} ({index}/{len(places)})...")
        try:
            features = ox.features_from_point(
                (point_wgs84.y, point_wgs84.x),
                tags=TAGS,
                dist=RADIUS,
            )
        except InsufficientResponseError:
            print(f"Aucun objet correspondant aux tags OSM pour {place.nom_du_lieu} ; compteurs à zéro.")
            counts = count_features(pd.DataFrame())
        else:
            counts = count_features(features)
        row = {
            "zone": place.nom_du_lieu,
            "latitude": point_wgs84.y,
            "longitude": point_wgs84.x,
        }
        row.update(counts)
        row["km_plage"] = (
            round(float(beach_geometries.distance(point).min()) / 1000, 2)
            if beach_geometries is not None
            else BEACH_SEARCH / 1000
        )
        rows.append(row)

    dataset = pd.DataFrame(rows)
    dataset.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")
    print(f"{len(dataset)} lieux enregistrés dans {OUTPUT_FILE}.")
    if beach_geometries is None:
        print("Aucune plage OSM trouvée dans la zone de recherche ; km_plage est plafonné à 5 km.")


if __name__ == "__main__":
    main()
