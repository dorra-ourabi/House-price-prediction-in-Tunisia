import importlib.util
from pathlib import Path

import pytest

pytest.importorskip("geopandas")
pytest.importorskip("osmnx")

import geopandas as gpd
import pandas as pd
from shapely.geometry import Point, box


MODULE_PATH = Path(__file__).resolve().parents[1] / "data" / "dataset.py"
SPEC = importlib.util.spec_from_file_location("dataset", MODULE_PATH)
dataset = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(dataset)


def boundary_frame(names=None):
    names = dataset.PLACES if names is None else names
    return gpd.GeoDataFrame(
        {"name": names},
        geometry=[
            box(index * 20, 0, index * 20 + 10, 10)
            for index in range(len(names))
        ],
        crs=f"EPSG:{dataset.UTM}",
    )


def test_load_boundaries_returns_only_available_polygon_names(tmp_path):
    path = tmp_path / "boundaries.geojson"
    boundary_frame(dataset.PLACES[:-1]).to_file(path, driver="GeoJSON")

    result, overlaps = dataset.load_boundaries(path)

    assert len(result) == len(dataset.PLACES) - 1
    assert dataset.PLACES[-1] not in result["zone"].tolist()
    assert overlaps == []


def test_load_boundaries_normalizes_names_and_returns_all_50(tmp_path):
    frame = boundary_frame()
    frame["name"] = frame["name"].map(lambda name: name.upper())
    path = tmp_path / "boundaries.geojson"
    frame.to_file(path, driver="GeoJSON")

    result, overlaps = dataset.load_boundaries(path)

    assert result["zone"].tolist() == dataset.PLACES
    assert len(result) == 50
    assert result.geometry.geom_type.isin(["Polygon", "MultiPolygon"]).all()
    assert overlaps == []


def test_assign_features_uses_polygon_and_never_duplicates_objects():
    boundaries = gpd.GeoDataFrame(
        {"zone": ["Alpha", "Beta"]},
        geometry=[box(0, 0, 10, 10), box(20, 0, 30, 10)],
        crs=f"EPSG:{dataset.UTM}",
    )
    features = gpd.GeoDataFrame(
        {"amenity": ["cafe", "bank"]},
        index=pd.MultiIndex.from_tuples(
            [("node", 1), ("node", 2)], names=["element", "id"]
        ),
        geometry=[Point(5, 5), Point(25, 5)],
        crs=f"EPSG:{dataset.UTM}",
    )
    features["osm_id"] = features.index.map(
        lambda parts: "/".join(str(part) for part in parts)
    )

    result = dataset.assign_features(features, boundaries)

    assert result[["osm_id", "zone"]].values.tolist() == [
        ["node/1", "Alpha"],
        ["node/2", "Beta"],
    ]
    assert result["osm_id"].is_unique


def test_boundary_validation_skips_both_overlapping_neighborhoods(tmp_path, monkeypatch):
    frame = boundary_frame(["Alpha", "Beta"])
    frame.loc[1, "geometry"] = box(5, 0, 15, 10)
    path = tmp_path / "boundaries.geojson"
    frame.to_file(path, driver="GeoJSON")
    monkeypatch.setattr(dataset, "PLACES", ["Alpha", "Beta"])

    result, overlaps = dataset.load_boundaries(path)

    assert result.empty
    assert overlaps == [("Alpha", "Beta")]


def test_validate_boundaries_preserves_zone_metadata():
    frame = gpd.GeoDataFrame(
        {
            "zone": ["Alpha"],
            "zone_type": ["admin_level_6"],
            "admin_level": ["6"],
            "source_osm_id": ["relation/123"],
        },
        geometry=[box(0, 0, 10, 10)],
        crs=f"EPSG:{dataset.UTM}",
    )

    result, overlaps = dataset.validate_boundaries(frame)

    assert result.loc[0, "zone_type"] == "admin_level_6"
    assert result.loc[0, "admin_level"] == "6"
    assert result.loc[0, "source_osm_id"] == "relation/123"
    assert overlaps == []


def test_fetch_osm_boundaries_matches_polygon_names_and_skips_points(monkeypatch):
    monkeypatch.setattr(dataset, "PLACES", ["Alpha", "Beta", "Gamma"])
    candidates = gpd.GeoDataFrame(
        {
            "name": ["Alpha", "Beta", "Unknown"],
            "place": ["neighbourhood", "suburb", "locality"],
        },
        geometry=[
            box(0, 0, 10, 10),
            Point(20, 5),
            box(40, 0, 50, 10),
        ],
        crs=f"EPSG:{dataset.UTM}",
    )
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(
            dataset.ox,
            "geocode_to_gdf",
            lambda queries: gpd.GeoDataFrame(
                geometry=[box(-1, -1, 60, 40)], crs="EPSG:4326"
            ),
        )
        patch.setattr(dataset.ox, "features_from_polygon", lambda polygon, tags: candidates)
        result, overlaps = dataset.fetch_osm_boundaries()

    assert result["zone"].tolist() == ["Alpha"]
    assert overlaps == []
    assert len(dataset.BOUNDARY_QUERIES) == 4


def test_fetch_osm_boundaries_includes_unlisted_named_osm_neighborhoods(monkeypatch):
    monkeypatch.setattr(dataset, "PLACES", ["Alpha"])
    candidates = gpd.GeoDataFrame(
        {
            "name": ["Alpha", "Cité du Parc"],
            "place": ["neighbourhood", "neighbourhood"],
        },
        geometry=[box(0, 0, 10, 10), box(20, 0, 30, 10)],
        crs=f"EPSG:{dataset.UTM}",
    )
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(
            dataset.ox,
            "geocode_to_gdf",
            lambda queries: gpd.GeoDataFrame(
                geometry=[box(-1, -1, 60, 40)], crs="EPSG:4326"
            ),
        )
        patch.setattr(dataset.ox, "features_from_polygon", lambda polygon, tags: candidates)
        result, overlaps = dataset.fetch_osm_boundaries()

    assert result["zone"].tolist() == ["Alpha", "Cité du Parc"]
    assert overlaps == []
    assert dataset.BOUNDARY_TAGS == {
        "place": ["neighbourhood", "suburb", "quarter"],
        "boundary": "administrative",
    }


def test_fetch_osm_boundaries_includes_admin_level_six_polygons(monkeypatch):
    monkeypatch.setattr(dataset, "PLACES", ["Alpha"])
    candidates = gpd.GeoDataFrame(
        {
            "name": ["Alpha", "Municipality Beta"],
            "place": ["neighbourhood", None],
            "admin_level": [None, "6"],
        },
        index=pd.MultiIndex.from_tuples(
            [("relation", 1), ("relation", 2)], names=["element", "id"]
        ),
        geometry=[box(0, 0, 10, 10), box(20, 0, 30, 10)],
        crs=f"EPSG:{dataset.UTM}",
    )
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(
            dataset.ox,
            "geocode_to_gdf",
            lambda queries: gpd.GeoDataFrame(
                geometry=[box(-1, -1, 60, 40)], crs="EPSG:4326"
            ),
        )
        patch.setattr(dataset.ox, "features_from_polygon", lambda polygon, tags: candidates)
        result, overlaps = dataset.fetch_osm_boundaries()

    extra = result.loc[result["zone"].eq("Municipality Beta")].iloc[0]
    assert extra["zone_type"] == "admin_level_6"
    assert extra["admin_level"] == "6"
    assert extra["source_osm_id"] == "relation/2"
    assert overlaps == []


def test_official_counts_comparison_reports_differences_and_missing_values(tmp_path):
    official_path = tmp_path / "official.csv"
    pd.DataFrame(
        {"name": [dataset.PLACES[0]], "nb_cafes": [3]}
    ).to_csv(official_path, index=False)
    aggregated = pd.DataFrame(
        {
            "zone": dataset.PLACES,
            **{metric: [0] * len(dataset.PLACES) for metric in dataset.COUNT_COLUMNS},
        }
    )
    aggregated.loc[0, "nb_cafes"] = 7

    comparison = dataset.compare_official_counts(aggregated, official_path)

    assert comparison.loc[0, "nb_cafes_difference"] == 4
    assert not comparison.loc[0, "official_data_missing"]
    assert comparison.loc[1, "official_data_missing"]


def test_official_counts_comparison_rejects_non_numeric_values(tmp_path):
    official_path = tmp_path / "official.csv"
    pd.DataFrame(
        {"name": [dataset.PLACES[0]], "nb_cafes": ["unknown"]}
    ).to_csv(official_path, index=False)
    aggregated = pd.DataFrame(
        {
            "zone": dataset.PLACES,
            **{metric: [0] * len(dataset.PLACES) for metric in dataset.COUNT_COLUMNS},
        }
    )

    with pytest.raises(ValueError, match="non numériques"):
        dataset.compare_official_counts(aggregated, official_path)
