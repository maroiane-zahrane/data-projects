"""Download the public data used by the projects into data/. Run this first, once."""

import subprocess
import urllib.request
from pathlib import Path

import pyreadr

DATA = Path(__file__).parent / "data"

# folder name: GitHub repository
REPOSITORIES = {
    "corpus": "ZUGFeRD/corpus",
    "eInvoicing-EN16931": "ConnectingEurope/eInvoicing-EN16931",
    "olist": "olist/work-at-olist-data",
    "or2": "allanvc/onlineretail2",
    "world-mineral-production": "datasets/world-mineral-production",
    "world-population-prospects": "datasets/world-population-prospects",
    "tourist-arrivals": "datasets/tourist-arrivals",
    "coffee-production": "datasets/coffee-production",
    "cocoa-production": "datasets/cocoa-production",
    "orbital-launches": "datasets/orbital-launches",
    "bigtech-capex": "datasets/bigtech-capex",
}

# path in data/: address
FILES = {
    "bank/bank-full.csv": "https://raw.githubusercontent.com/selva86/datasets/master/bank-full.csv",
    "owid/energy-data.csv": "https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv",
}

DATA.mkdir(exist_ok=True)

for folder, repository in REPOSITORIES.items():
    if not (DATA / folder).exists():
        print("Cloning", repository)
        url = f"https://github.com/{repository}"
        subprocess.run(["git", "clone", "-q", "--depth", "1", url, str(DATA / folder)], check=True)

for path, url in FILES.items():
    target = DATA / path
    target.parent.mkdir(exist_ok=True)
    print("Downloading", target.name)
    urllib.request.urlretrieve(url, target)

# Online Retail II is published as an R file, converted once to parquet
retail = pyreadr.read_r(str(DATA / "or2/data/onlineretail2.rda"))
next(iter(retail.values())).to_parquet(DATA / "retail.parquet")
print("Done")
