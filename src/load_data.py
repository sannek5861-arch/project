import csv


def parse_float(value):
    if value is None:
        return None
    cleaned = str(value).strip()
    if not cleaned or cleaned.upper() in ("NA", "NAN", "NULL", "?"):
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def load_cars(csv_path="data/source.csv", encoding="utf-8"):
    records = []
    with open(csv_path, mode="r", encoding=encoding, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            make = (row.get("Make") or "").strip()
            year_raw = parse_float(row.get("Year"))
            horsepower = parse_float(row.get("Engine HP"))
            price = parse_float(row.get("MSRP"))

            if not make or year_raw is None or horsepower is None or price is None:
                continue
            if horsepower <= 0 or price <= 0:
                continue

            records.append({
                "make": make,
                "year": int(year_raw),
                "horsepower": horsepower,
                "price": price,
                "price_per_hp": price / horsepower,
            })
    return records