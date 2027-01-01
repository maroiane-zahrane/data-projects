"""Predict how many flights a jet engine has left, and what that is worth against a fixed schedule.
Data: NASA C-MAPSS FD001, simulated turbofan engines run until failure."""
import json, pathlib, sys
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import GroupKFold
HERE = pathlib.Path(__file__).parent; ROOT = HERE.parent; sys.path.insert(0, str(ROOT)); import style as S
COLS = ["engine", "cycle", "op1", "op2", "op3"] + [f"s{i}" for i in range(1, 22)]
read = lambda n: pd.read_csv(ROOT / f"data/nasa/{n}_FD001.txt", sep=r"\s+", header=None, names=COLS)
train, test = read("train"), read("test"); truth = pd.read_csv(ROOT / "data/nasa/RUL_FD001.txt", header=None)[0].to_numpy()
CAP = 125  # early in life sensors carry no wear signal, so the target is capped (standard practice on this dataset)
train["rul"] = train.groupby("engine").cycle.transform("max") - train.cycle
SENSORS = [c for c in COLS[5:] if train[c].std() > 1e-3]

def features(d):
    """Past only: smoothed level, drift against the engine's own first 20 cycles, and short term slope."""
    g = d.groupby("engine"); out = {"cycle": d.cycle}
    for c in SENSORS:
        m = g[c].transform(lambda x: x.rolling(15, min_periods=1).mean())
        out[f"{c}_level"] = m; out[f"{c}_drift"] = m - g[c].transform(lambda x: x.iloc[:20].expanding().mean().reindex(x.index).ffill())
        out[f"{c}_slope"] = m.groupby(d.engine).diff(10).fillna(0)
    return pd.DataFrame(out)
model = lambda: HistGradientBoostingRegressor(max_iter=250, learning_rate=.04, max_leaf_nodes=15, min_samples_leaf=60, l2_regularization=1, random_state=0)
X, y = features(train), train.rul.clip(upper=CAP)
oof = np.zeros(len(train))                                  # every engine is predicted by a model that never saw it
for a, b in GroupKFold(10).split(X, y, train.engine): oof[b] = model().fit(X.iloc[a], y.iloc[a]).predict(X.iloc[b])
final = model().fit(X, y); last = test.groupby("engine").cycle.idxmax(); pred = final.predict(features(test).loc[last]); t = np.minimum(truth, CAP)
rmse = lambda a, b: float(np.sqrt(np.mean((a - b) ** 2)))

# What is it worth? Three maintenance policies on the 100 run to failure engines.
train["oof"] = oof; life = train.groupby("engine").cycle.max()
def predictive(th):
    stop = {}
    for e, d in train.groupby("engine"):
        alert = (d.oof.rolling(3).mean() < th).to_numpy(); stop[e] = int(d.cycle.iloc[alert.argmax()]) if alert.any() else None
    s = pd.Series(stop, dtype="float"); fail = int(s.isna().sum() + (s >= life).sum()); return fail, s.fillna(life)
fixed = int(life.min()) - 1                                  # longest fixed schedule without any failure
curve = [dict(threshold=th, failures=(r := predictive(th))[0], used=float(r[1].sum() / life.sum())) for th in range(5, 61, 5)]
pick = next(c for c in curve if c["failures"] == 0); _, stop = predictive(pick["threshold"])
# honest version: the threshold is chosen on half of the engines and judged on the other half, 200 times
rng = np.random.default_rng(0); H = []
S_ = {th: predictive(th)[1] for th in range(5, 61, 5)}
for _ in range(200):
    p = rng.permutation(life.index); A, B = p[:50], p[50:]
    th = next((k for k in S_ if (S_[k][A] < life[A]).all()), 60); H.append(((S_[th][B] >= life[B]).sum() / 50, S_[th][B].sum() / life[B].sum(), (min(life[A].min() - 1, 10**9) >= life[B]).mean()))
H = np.array(H)
imp = None
res = dict(rows=len(train) + len(test), engines=200, rmse_test=rmse(pred, t), rmse_baseline=rmse(np.full(100, y.mean()), t), rmse_cv=rmse(oof, y.to_numpy()),
    life_min=int(life.min()), life_max=int(life.max()), life_mean=float(life.mean()), fixed_cycle=fixed, fixed_used=float(fixed * 100 / life.sum()),
    predictive=pick, extra_flights=int(stop.sum() - fixed * 100), extra_pct=float(stop.sum() / (fixed * 100) - 1), curve=curve,
    holdout=dict(failure_rate=float(H[:, 0].mean()), used=float(H[:, 1].mean()), fixed_failure_rate=float(H[:, 2].mean())), within_20=float(np.mean(np.abs(pred - t) <= 20)),
    examples={int(e): [[int(c), int(r), round(float(o))] for c, r, o in d[["cycle", "rul", "oof"]].iloc[::4].to_numpy()] for e, d in train[train.engine.isin([1, 24, 39, 69, 92])].groupby("engine")},
    lives=life.tolist(), stops=[int(v) for v in stop])
json.dump(res, open(HERE / "results.json", "w"), indent=1)
print({k: v for k, v in res.items() if k not in ("examples", "lives", "stops")})
fig, ax = S.plt.subplots(figsize=(11, 6)); o = life.sort_values(); x = np.arange(100)
ax.bar(x, o, color=S.SOFT, width=.8, label="Life left unused"); ax.bar(x, stop[o.index], color=S.INK, width=.8, label="Flown with predictions"); ax.axhline(fixed, color=S.ACCENT, lw=3, label=f"Fixed schedule, everyone stops at {fixed}")
ax.set_title(f"{res['extra_pct']:.0%} more flights from the same engines, no failure"); ax.set_xlabel("100 engines, shortest life to longest"); ax.set_ylabel("Flights"); ax.set_xticks([]); ax.legend(frameon=False, loc="upper left"); S.save(fig, HERE / "chart.png")
