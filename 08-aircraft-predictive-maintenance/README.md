![Prediction of aircraft engine failures](assets/cover.png)

**Reads engine sensors and estimates how many flights are left before maintenance is needed.**

## +52% flights per engine compared with replacement on a fixed date

**The problem.** Jet engines are often replaced on a fixed date, to be safe. Many are taken off while they could still fly.

**What I built.** My model reads the sensors on every flight and predicts how many are left before the failure.

**The result.** On engines simulated by NASA, it gets 52% more flights than a fixed date, with slightly fewer failures.

| **94%** | **11 flights** | **1.1%** |
|:---:|:---:|:---:|
| of each engine's life is used, against 62% with a fixed date | of average error, on engines it had never seen | failures, against 1.7% with a fixed date |

## Results

![Results](assets/results.png)

> **Worth knowing.** Two engines of the same model, used the same way. One lasts 128 flights, the other 362.

## How it works

```mermaid
flowchart LR
    S1["<b>Listen</b><br/>Sensors, flight after flight"]
    S2["<b>Learn</b><br/>Gradient boosting on 100 engines"]
    S3["<b>Predict</b><br/>Flights left before failure"]
    S4["<b>Act</b><br/>Stop 15 flights ahead"]
    S1 --> S2 --> S3 --> S4
```

## Inside the code

`predict.py`

```python
def features(d):
    """Past only: smoothed level, drift against the engine's own first 20 cycles, and short term slope."""
    g = d.groupby("engine"); out = {"cycle": d.cycle}
    for c in SENSORS:
        m = g[c].transform(lambda x: x.rolling(15, min_periods=1).mean())
        out[f"{c}_level"] = m; out[f"{c}_drift"] = m - g[c].transform(lambda x: x.iloc[:20].expanding().mean().reindex(x.index).ffill())
        out[f"{c}_slope"] = m.groupby(d.engine).diff(10).fillna(0)
    return pd.DataFrame(out)
```

## Run it

```
python 08-aircraft-predictive-maintenance/predict.py
```

## Source and limits

NASA C MAPSS FD001, engines simulated by NASA, not airline data. Independent work, not affiliated with NASA. +52% is on the 100 training engines, each judged by a model that never saw it.

[Back to all projects](../README.md)
