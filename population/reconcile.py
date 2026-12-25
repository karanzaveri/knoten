"""Reconcile the Berlin Environmental Atlas to the 2024 primary-residence register."""
import gzip
import json
import sys
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).parent
SNAPSHOT = HERE / "blocks.json.gz"
REGISTER = 3_897_145
NETWORK = json.loads((ROOT / "network/map.json").read_bytes())
SAMPLE = NETWORK["metadata"]["density"]["url"]
CITY = SAMPLE.split("&bbox=")[0]


def build():
    from shapely.geometry import shape
    import requests

    def layer(filename, url):
        path = ROOT / "data" / filename
        if not path.exists():
            path.parent.mkdir(exist_ok=True, parents=True)
            response = requests.get(url, timeout=120)
            response.raise_for_status()
            path.write_bytes(response.content)
        data = json.loads(path.read_bytes())
        assert len(data["features"]) == int(data["numberMatched"])
        return data["features"]

    sample = {row["id"] for row in layer("density.json", SAMPLE)}
    rows = []
    for row in layer("density_city.json", CITY):
        centre = shape(row["geometry"]).centroid
        population = row["properties"]["ew2024"]
        assert isinstance(population, int) and population >= 0
        rows.append([row["id"], population, centre.x, centre.y, row["id"] in sample])
    assert len(sample) == sum(row[-1] for row in rows)
    SNAPSHOT.write_bytes(gzip.compress(json.dumps(rows).encode(), mtime=0))


def audit():
    rows = json.loads(gzip.decompress(SNAPSHOT.read_bytes()))
    assert len(rows) == len({row[0] for row in rows}) == 26426
    city = sum(row[1] for row in rows)
    clipped = sum(row[1] for row in rows if row[-1])
    grid = Counter()
    for _, residents, x, y, included in rows:
        if residents and 13.30 <= x < 13.53 and 52.46 <= y < 52.57:
            assert included
            grid[int((x - 13.30) * 40), int((y - 52.46) * 60)] += residents
    assert sorted(grid.values()) == sorted(stop["population"] for stop in NETWORK["stops"])
    represented = sum(grid.values())
    return dict(reference_date="2024-12-31", registered_residents=REGISTER,
                city_blocks=len(rows), city_block_population=city, register_residual=REGISTER-city,
                bbox_blocks=sum(row[-1] for row in rows), bbox_population=clipped,
                outside_bbox=city-clipped, removed_by_centroid=clipped-represented,
                study_population=represented, demand_points=len(grid), aggregation_loss=0,
                study_pct_register=round(100*represented/REGISTER, 3),
                source_url=CITY, study_url=SAMPLE,
                register_url="https://download.statistik-berlin-brandenburg.de/767e1e451c46feaf/b113bc178e46/SB_A01-05-00_2024h02_BE.pdf#page=6",
                methodology_url="https://www.berlin.de/umweltatlas/_assets/nutzung/einwohnerdichte/2024/de-texte/k606_2024.pdf#page=3",
                retrieved="2026-12-25", publisher="Amt für Statistik Berlin-Brandenburg / Einwohnerdichte 2024 (Umweltatlas)",
                license="CC BY 3.0 DE", classification="Derived from observed public data")


if __name__ == "__main__":
    if "--build" in sys.argv:
        build()
    result = audit()
    destination = HERE / "audit.json"
    if "--build" in sys.argv:
        destination.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    assert result == json.loads(destination.read_bytes())
    print(result)
