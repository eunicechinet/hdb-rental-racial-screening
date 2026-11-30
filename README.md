# Regardless of race, language or religion? Not in the rental market.

### [Read the story →](https://eunicechinet.github.io/hdb-rental-racial-screening/) · [Read the analysis →](notebooks/analysis.ipynb)

By **Eunice Chin** and **Foo Ying Qi**

Written for CS4023 Advanced Photojournalism, NTU Wee Kim Wee School of Communication and Information (WKWSCI)

---

## About

Racial preferences have largely disappeared from the wording of Singapore's online room listings. This project asks whether they have disappeared from the renting itself. The repo holds the interactive story and the data and Python analysis behind it.

## Findings

- **65 of 2,000** PropertyGuru HDB room listings (3.2%) screened tenants. Only **4** named a race outright; most used language (33), religious diet (19, two of them also counted under language) or nationality (11) rules.
- In a paired test of **100** rooms, a Chinese applicant was offered every room. Identical Malay and Indian applicants were turned away from **35** and **41** of the same rooms.
- Rooms carrying PropertyGuru's **"Everyone Welcome"** tag still turned the Indian applicant away from 18 of 50 and the Malay applicant from 14 of 50.

## Method

**Dataset 1: 2,000 listings.** HDB room-rental listings scraped from PropertyGuru on 18 and 19 September 2026. A keyword search, built from a hand-coded pilot of 300 listings, flagged 313 listings mentioning race, language, religious diet or nationality. We read every flagged listing and kept the 65 that set a requirement filtering tenants. Reading caught inclusive phrases ("all races welcome") and disguised words ("i.n.d.i.a.n", "C'hinese") that keywords alone get wrong.

**Datasets 2 and 3: paired messaging test.** Three fictional applicants, Lim Jia Hui (Chinese), Nur Aisyah Rahman (Malay) and Priya Krishnan (Indian), messaged the same agent about the same HDB common room on the same day in October 2026, a few hours apart. All were Singaporean women aged 24 to 26 with office jobs asking for a 12-month lease, so the name was the only race signal. There were two samples of 50 rooms:

- **A:** listings stating no tenant preference and without the "Everyone Welcome" tag
- **B:** listings with the "Everyone Welcome" tag and no other preference stated

One listing per agent. No viewings were booked, and every positive reply got a polite withdrawal. Listings that were already taken, or that ignored all three applicants for 24 hours, were replaced.

Each reply was coded as **viewing offered**, **told no**, **never replied** or **went silent after checking with the owner**. Each rejection was also coded by its main stated reason.

## Repository

| Path | What it is |
| --- | --- |
| [`index.html`](index.html) | The interactive story (served by GitHub Pages) |
| [`notebooks/analysis.ipynb`](notebooks/analysis.ipynb) | The analysis: every number and chart in the story, with significance tests |
| [`data/listings.csv`](data/listings.csv) | 2,000 listings: town, room type, furnishing, rent, dates and first-pass keyword flags |
| [`data/screening_codes.csv`](data/screening_codes.csv) | The 65 screening listings, each with its category and the phrase that set the rule |
| [`data/field_test.csv`](data/field_test.csv) | The 100 tested rooms: sample, street, each applicant's outcome and the agents' replies |
| [`data/rejection_reasons.csv`](data/rejection_reasons.csv) | Hand-coded reason for each rejection |
| [`scripts/`](scripts) | Python that cleans and anonymises the raw data, and builds and runs the notebook |

## Privacy

The raw files are not published. Before release we removed agent names, phone numbers, CEA registration numbers, agencies, listing links, block and unit numbers, photos and the full listing text. The applicants are fictional; no real tenant's data was collected.

## Run it yourself

```bash
python -m venv .venv && source .venv/bin/activate
```

```bash
pip install -r requirements.txt
```

```bash
jupyter notebook notebooks/analysis.ipynb
```

The scripts in `scripts/` need the raw data in `data/raw/`, which is not included. The notebook runs from the published files in `data/`.

## Notes on the data

- `listing_no` follows scrape order, so it does not identify a listing on PropertyGuru.
- In test 12, the agent sent Aisyah the same reply as Priya, still addressed "Hi Priya". It is kept as recorded.
- In test 41, the agent first told Priya the owners wanted a Chinese tenant, then offered a viewing. It is coded as told no, as in the story.
