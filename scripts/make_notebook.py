"""Write notebooks/analysis.ipynb from the cells below, then run it so the
outputs and charts are saved in the file (GitHub shows them without running).

Run from the repo root:  python scripts/make_notebook.py
"""

from pathlib import Path

import nbformat as nbf
from nbclient import NotebookClient

md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell

cells = [
    md("""# Racial screening in Singapore's HDB room rentals: the analysis

This notebook reproduces every number in the story
[*Regardless of race, language or religion? Not in the rental market.*](https://eunicechinet.github.io/hdb-rental-racial-screening/)
from the anonymised data in `data/`.

1. **Listings:** how many of 2,000 PropertyGuru HDB room listings screened tenants, and how.
2. **Field test:** what happened when three near-identical applicants of different races asked about the same 100 rooms.

Method in short: see the [README](../README.md)."""),
    code("""import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import binomtest, fisher_exact

plt.rcParams.update({"figure.dpi": 120, "font.size": 10, "axes.spines.top": False, "axes.spines.right": False})

listings = pd.read_csv("../data/listings.csv")
codes = pd.read_csv("../data/screening_codes.csv")
tests = pd.read_csv("../data/field_test.csv")
reasons = pd.read_csv("../data/rejection_reasons.csv")

APPLICANTS = {"jia_hui": "Lim Jia Hui (Chinese)", "aisyah": "Nur Aisyah Rahman (Malay)", "priya": "Priya Krishnan (Indian)"}
OUTCOMES = {"positive": "Viewing offered", "told_no": "Told no", "never_replied": "Never replied", "silent_after_check": "Went silent after checking"}
COLOURS = {"positive": "#2f7d4f", "told_no": "#a3201a", "never_replied": "#9a968c", "silent_after_check": "#d4a373"}
len(listings), len(codes), len(tests)"""),
    md("""## Part 1: 2,000 listings

The listings were scraped on 18 and 19 September 2026. Almost three in four were common rooms."""),
    code("""listings.groupby("date_collected").size().rename("listings").to_frame()"""),
    code("""listings["room_type"].value_counts().rename("listings").to_frame()"""),
    md("""### First pass: keyword search

A keyword search (built from a hand-coded pilot of 300 listings) flags any listing that mentions race, language,
religious diet or nationality. A flag only means *someone should read this listing*: most hits are harmless,
such as "near Chinese Garden MRT" or "all races welcome"."""),
    code("""kw = listings.filter(like="kw_")
flagged = kw.any(axis=1)
print(f"Flagged by at least one keyword family: {flagged.sum()} of {len(listings)} listings")
kw.sum().rename(lambda c: c.removeprefix("kw_")).rename("listings flagged").to_frame()"""),
    md("""### Second pass: reading every flagged listing

Each flagged listing was read and coded by hand. A listing counts as **screening** only if it sets a requirement
that filters tenants. Two listings set both a language and a religious diet rule; as in the story, they are counted
once, under language."""),
    code("""ORDER = ["language", "religious_diet", "nationality", "race"]
by_cat = codes["category"].value_counts().reindex(ORDER)
print(f"Listings that screened tenants: {len(codes)} of {len(listings)} ({len(codes) / len(listings):.1%})")
print(f"Kept after reading: {len(codes)} of {flagged.sum()} flagged listings")

fig, ax = plt.subplots(figsize=(6.5, 2.6))
ax.barh(by_cat.index.str.replace("_", " ").str.capitalize()[::-1], by_cat.values[::-1], color="#3a3a37")
also = codes["also_category"].value_counts()
for y, (cat, v) in enumerate(by_cat[::-1].items()):
    extra = f"  (+{also[cat]} counted under language)" if cat in also else ""
    ax.text(v + 0.5, y, f"{v}{extra}", va="center")
ax.set_xlabel("Listings")
ax.set_title("Language rules, not race, were the most common screen", loc="left", fontsize=11)
plt.tight_layout()"""),
    md("""Only four listings named a race. Two of those disguised the word, which a plain keyword search would miss:"""),
    code("""codes.loc[codes["category"] == "race", ["listing_no", "phrase"]]"""),
    md("""A sample of the wording behind each category:"""),
    code("""codes.groupby("category").head(3).sort_values("category")[["category", "phrase"]]"""),
    md("""## Part 2: The field test

Three fictional Singaporean women aged 24 to 26 with office jobs (only their names differed) messaged the same agent about
the same HDB common room on the same day, hours apart. There were two samples of 50 rooms:

- **A:** listings that stated no tenant preference
- **B:** listings carrying PropertyGuru's "Everyone Welcome" tag

Each reply was coded into one of four outcomes."""),
    code("""outcomes = pd.DataFrame({APPLICANTS[a]: tests[f"{a}_outcome"].value_counts() for a in APPLICANTS}).reindex(list(OUTCOMES)).fillna(0).astype(int)
outcomes.index = outcomes.index.map(OUTCOMES)
outcomes.loc["Turned away (not offered a viewing)"] = len(tests) - outcomes.loc["Viewing offered"]
outcomes"""),
    code("""fig, ax = plt.subplots(figsize=(7, 2.4))
names = list(APPLICANTS)[::-1]
left = pd.Series(0, index=names)
for o in OUTCOMES:
    vals = pd.Series({a: (tests[f"{a}_outcome"] == o).sum() for a in names})
    ax.barh([APPLICANTS[a] for a in names], vals, left=left, color=COLOURS[o], label=OUTCOMES[o])
    for i, a in enumerate(names):
        if vals[a] >= 5:
            ax.text(left[a] + vals[a] / 2, i, str(vals[a]), va="center", ha="center", color="white", fontsize=9)
    left += vals
ax.set_xlim(0, 100)
ax.set_xlabel("Rooms (of 100)")
ax.legend(ncol=4, fontsize=8, frameon=False, loc="upper center", bbox_to_anchor=(0.45, -0.32))
ax.set_title("Every room was open to Jia Hui. Aisyah was turned away from 35, Priya from 41", loc="left", fontsize=11)
plt.tight_layout()"""),
    md("""### Is the gap bigger than chance?

The test is paired: each room was asked about by all three applicants, so a room being taken cannot explain a gap.
Jia Hui was offered every room, so every room that turned away Priya or Aisyah is a room where only the Chinese
applicant was welcome, with no rooms the other way round. A sign test asks how likely a split that lopsided would be
if race made no difference."""),
    code("""rows = []
for a in ["priya", "aisyah"]:
    only_chinese = ((tests["jia_hui_outcome"] == "positive") & (tests[f"{a}_outcome"] != "positive")).sum()
    only_other = ((tests["jia_hui_outcome"] != "positive") & (tests[f"{a}_outcome"] == "positive")).sum()
    p = binomtest(only_chinese, only_chinese + only_other, 0.5).pvalue
    rows.append({"applicant": APPLICANTS[a], "rooms offered only to Jia Hui": only_chinese, "rooms offered only to this applicant": only_other, "sign test p-value": f"{p:.1e}"})
pd.DataFrame(rows)"""),
    md("""### Did the "Everyone Welcome" tag make a difference?

Tagged rooms turned the Malay and Indian applicants away somewhat less often than untagged rooms, but still
turned Priya away from 18 of 50 and Aisyah from 14 of 50."""),
    code("""turned = tests.assign(**{a: tests[f"{a}_outcome"] != "positive" for a in ["priya", "aisyah"]})
by_sample = turned.groupby("sample")[["priya", "aisyah"]].sum()
by_sample.index = by_sample.index.map({"A_no_preference": "A: no stated preference", "B_everyone_welcome": "B: Everyone Welcome tag"})
by_sample.columns = ["Priya turned away (of 50)", "Aisyah turned away (of 50)"]
display(by_sample)

for col in by_sample.columns:
    a, b = by_sample[col]
    _, p = fisher_exact([[a, 50 - a], [b, 50 - b]])
    print(f"{col.split()[0]}: {a} vs {b} rooms, Fisher's exact p = {p:.2f}")"""),
    md("""The gap between the samples is within what chance alone could produce (both p-values are well above 0.05), and
with 50 rooms per sample a modest real effect could also go undetected. What the data does show is that the tag
did not stop applicants being turned away."""),
    md("""### How agents said no

Each rejection was coded by its main stated reason. Most gave none ("profile doesn't match").
Replies that cited race and something else were counted as race named."""),
    code("""LABELS = {"no_reason_given": "No reason given", "race_named": "Race named", "language": "Language", "religion": "Religion or diet"}
table = reasons.pivot_table(index="reason", columns="applicant", aggfunc="size", fill_value=0)[["priya", "aisyah"]]
table = table.reindex(list(LABELS)).fillna(0).astype(int).rename(index=LABELS, columns={"priya": "Priya", "aisyah": "Aisyah"})
table.loc["Total told no"] = table.sum()
table"""),
    code("""quotes = tests.melt(id_vars="test_id", value_vars=["priya_reply", "aisyah_reply"], var_name="to", value_name="reply")
quotes = quotes.merge(reasons.assign(to=reasons["applicant"] + "_reply"), on=["test_id", "to"])
quotes.loc[quotes["reason"] != "no_reason_given", ["to", "reason", "reply"]].sort_values("reason")"""),
    md("""## Limits

- 100 rooms from one platform over a few days in October 2026: a snapshot, not a rate for the whole market.
- Each applicant sent one message per room. Differences in wording were small, but not zero.
- "Never replied" and "went silent" may sometimes have nothing to do with race; the comparison that matters is
  against Jia Hui, who was never ignored.
- The listing coding is a judgement call. Every phrase is in `data/screening_codes.csv` so readers can check it."""),
]

nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}})
path = Path("notebooks/analysis.ipynb")
NotebookClient(nb, timeout=120, kernel_name="python3", resources={"metadata": {"path": "notebooks"}}).execute()
nbf.write(nb, path)
print(f"Wrote and ran {path}")
