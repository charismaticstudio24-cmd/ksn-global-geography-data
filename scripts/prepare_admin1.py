import csv
import zipfile
from pathlib import Path
import shapefile

ROOT = Path(__file__).resolve().parents[1]
ZIP_PATH = ROOT / "ne_10m_admin_1_states_provinces.zip"
EXTRACT_DIR = ROOT / "natural_earth_extracted"
OUT_PATH = ROOT / "natural_earth_admin1.csv"

if not ZIP_PATH.exists():
    raise FileNotFoundError(f"Missing source ZIP: {ZIP_PATH.name}")

EXTRACT_DIR.mkdir(exist_ok=True)
with zipfile.ZipFile(ZIP_PATH) as archive:
    archive.extractall(EXTRACT_DIR)

shp_files = list(EXTRACT_DIR.rglob("*.shp"))
if not shp_files:
    raise FileNotFoundError("No .shp file found inside the ZIP archive.")

reader = shapefile.Reader(str(shp_files[0]), encoding="utf-8")
field_names = [field[0] for field in reader.fields[1:]]
required = ["name", "admin", "iso_3166_2", "adm0_a3"]
missing = [field for field in required if field not in field_names]
if missing:
    raise ValueError(f"Expected Natural Earth fields not found: {missing}. Available: {field_names}")

with OUT_PATH.open("w", newline="", encoding="utf-8-sig") as output:
    writer = csv.DictWriter(output, fieldnames=required)
    writer.writeheader()
    for record in reader.iterRecords():
        row = dict(zip(field_names, record))
        writer.writerow({key: ("" if row.get(key) is None else str(row.get(key))).strip() for key in required})

print(f"Created {OUT_PATH.name} with {len(reader)} administrative-division records.")
print(f"Fields exported: {', '.join(required)}")
