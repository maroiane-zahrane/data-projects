"""Fetch every public source into data/. Run once before the projects."""
import pathlib, subprocess, urllib.request, pyreadr
D = pathlib.Path(__file__).parent / "data"; (D / "nasa").mkdir(parents=True, exist_ok=True)
for repo, name in [("ZUGFeRD/corpus", "corpus"),
                   ("ConnectingEurope/eInvoicing-EN16931", "eInvoicing-EN16931"), ("datasets/world-mineral-production", "world-mineral-production"), ("cisagov/kev-data", "kev-data"), *((f"datasets/{n}", n) for n in ("tourist-arrivals", "world-population-prospects", "coffee-production", "cocoa-production", "orbital-launches", "bigtech-capex")),
                   ("allanvc/onlineretail2", "or2")]:
    if not (D / name).exists(): subprocess.run(["git", "clone", "-q", "--depth", "1", f"https://github.com/{repo}", str(D / name)], check=True)
for f in ("train_FD001", "test_FD001", "RUL_FD001"): urllib.request.urlretrieve(f"https://raw.githubusercontent.com/LahiruJayasinghe/RUL-Net/master/CMAPSSData/{f}.txt", D / "nasa" / f"{f}.txt")
next(iter(pyreadr.read_r(str(D / "or2/data/onlineretail2.rda")).values())).to_parquet(D / "retail.parquet")
(D / "owid").mkdir(exist_ok=True); urllib.request.urlretrieve("https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv", D / "owid" / "energy-data.csv")
