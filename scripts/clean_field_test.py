"""Clean and anonymise the paired messaging test (Datasets 2 and 3).

Reads the two raw tracking sheets from data/raw/ (not published) and writes
data/field_test.csv, one row per listing, with:

- no agent names, phone numbers, agencies, listing links or block numbers
- each applicant's outcome coded into one of four categories
- replaced listings dropped (see README, "Cleaning")

Run from the repo root:  python scripts/clean_field_test.py
"""

import re
from pathlib import Path

import pandas as pd

RAW = Path("data/raw")
OUT = Path("data")

SAMPLES = {
    "A_no_preference": RAW / "field_test_untagged_raw.csv",
    "B_everyone_welcome": RAW / "field_test_everyone_welcome_raw.csv",
}

OUTCOME = {
    "yes": "positive",
    "no": "told_no",
    "no initial reply": "never_replied",
    "ghosted after checking with owner": "silent_after_check",
}

APPLICANTS = {"Chinese": "jia_hui", "Indian": "priya", "Malay": "aisyah"}

PHONE = re.compile(r"(\+?65[\s-]?)?\b[689]\d{3}[\s-]?\d{4}\b")


def code(value):
    """Map a raw cell to an outcome code, or None if the applicant was not tested."""
    if pd.isna(value) or not str(value).strip():
        return None
    return OUTCOME[str(value).strip().lower()]


def street_from_url(url):
    """'.../hdb-for-rent-694-jurong-west-central-1-500134114' -> 'Jurong West Central 1'.

    Drops the block number at the front and the listing ID at the end, so the
    street is kept but the exact block is not.
    """
    slug = url.strip().rsplit("/", 1)[-1].removeprefix("hdb-for-rent-")
    parts = slug.split("-")[:-1]  # drop listing ID
    if parts and re.fullmatch(r"\d+[a-z]?", parts[0]):
        parts = parts[1:]  # drop block number
    if len(parts) == 1 and parts[0].isdigit():
        return "Withheld (postal code only)"
    street = " ".join(parts).title()
    return street.replace("Saint George S", "Saint George's")


def clean_note(note):
    if pd.isna(note) or not str(note).strip():
        return ""
    text = re.sub(r"\s*\n\s*", " / ", str(note).strip())
    return PHONE.sub("[phone removed]", text)


rows = []
for sample, path in SAMPLES.items():
    raw = pd.read_csv(path, dtype=str)
    for _, r in raw.iterrows():
        outcomes = {APPLICANTS[a]: code(r[f"{a}_Avail"]) for a in APPLICANTS}
        if None in outcomes.values():
            continue  # replaced listing: unavailable or no reply to all three
        rows.append(
            {
                "sample": sample,
                "street": street_from_url(r["Listing"]),
                "landlord_race_if_stated": (r.get("Landlord") or "").strip() if pd.notna(r.get("Landlord")) else "",
                **{f"{k}_outcome": v for k, v in outcomes.items()},
                "priya_reply": clean_note(r.get("Indian_Notes")),
                "aisyah_reply": clean_note(r.get("Malay_Notes")),
            }
        )

df = pd.DataFrame(rows)
df.insert(0, "test_id", range(1, len(df) + 1))

assert len(df) == 100, len(df)
assert (df.groupby("sample").size() == 50).all()

OUT.mkdir(exist_ok=True)
df.to_csv(OUT / "field_test.csv", index=False)
print(f"Wrote {len(df)} listings to {OUT / 'field_test.csv'}")
