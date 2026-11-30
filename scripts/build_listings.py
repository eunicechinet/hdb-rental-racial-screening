"""Anonymise the 2,000 scraped listings and run the first-pass keyword search.

Reads data/raw/propertyguru_2000_listings.xlsx (not published: it holds agent
names, phone numbers, CEA numbers and full listing text) and writes
data/listings.csv with:

- listing_no (1 to 2,000, in scrape order), town, room type, furnishing,
  monthly rent and dates
- one True/False column per keyword family from the first pass

No listing text, links, addresses, agent or agency details are written out.
The final coding of each flagged listing was done by hand and lives in
data/screening_codes.csv.

Run from the repo root:  python scripts/build_listings.py
"""

import re
from pathlib import Path

import pandas as pd

RAW = Path("data/raw/propertyguru_2000_listings.xlsx")
OUT = Path("data/listings.csv")


def loose(word):
    """Match a word even when it is broken up with punctuation, e.g. 'i.n.d.i.a.n'."""
    return r"\b" + r"[\W_]?".join(re.escape(c) for c in word) + r"\b"


# Keyword families built from the 300-listing pilot. A hit here only means
# "a person should read this listing"; it is not a finding on its own.
KEYWORDS = {
    "race": [loose(w) for w in ["chinese", "malay", "indian", "eurasian"]]
    + [r"own race", r"\brace\b", r"\bprc\b"],
    "language": [
        r"mandarin", r"mandrine", r"cantonese", r"hokkien", r"teochew",
        r"chin\W?ese[- ]?speak", r"speak\w*\s+(?:english|chinese|mandarin|malay)",
        r"converse in", r"communicate in",
    ],
    "religious_diet": [r"halal", r"\bpork\b", r"\bbeef\b", r"\bmutton\b", r"\blard\b"],
    "nationality": [
        loose("malaysian"), r"\bmsia\b", r"马来西亚", r"\bexpats?\b",
        r"\bsc\b", r"\bpr\b", r"singaporean", r"foreigner", r"nationalit",
    ],
}


def price(text):
    m = re.search(r"[\d,]+", str(text))
    return int(m.group(0).replace(",", "")) if m else None


raw = pd.read_excel(RAW)
text = (raw["headline"].fillna("") + "\n" + raw["description_full"].fillna("")).str.lower()

out = pd.DataFrame(
    {
        "listing_no": range(1, len(raw) + 1),
        "town": raw["town_or_district"],
        "room_type": raw["room_type"].fillna("Not stated"),
        "furnishing": raw["furnishing"],
        "rent_sgd_month": raw["price_monthly"].map(price),
        "first_posted": pd.to_datetime(raw["first_posted_date"]).dt.date,
        "date_collected": raw["date_collected"],
    }
)
for family, patterns in KEYWORDS.items():
    out[f"kw_{family}"] = text.str.contains("|".join(patterns), regex=True)

assert len(out) == 2000
out.to_csv(OUT, index=False)
print(f"Wrote {len(out)} listings to {OUT}")
print(out.filter(like="kw_").sum().to_string())
