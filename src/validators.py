from storage_stub import DISEASE_OPTIONS


def normalize_disease(raw: str) -> str | None:
    cleaned = raw.strip().lower()
    mapping = {
        "gumboro": "Gumboro",
        "cekreh": "Cekrek",
        "cekrek": "Cekrek",
        "kepala bengkak": "Kepala Bengkak",
        "bengkak": "Kepala Bengkak",
    }
    result = mapping.get(cleaned)
    return result if result in DISEASE_OPTIONS else None


def parse_positive_int(raw: str) -> int | None:
    try:
        val = int(raw.strip())
        return val if val > 0 else None
    except ValueError:
        return None
