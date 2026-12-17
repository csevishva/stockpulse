"""StockPulse: build messy sample data, clean it, backtest the forecast."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
base = {"Wireless earbuds": 340, "Smart watch": 150, "Phone case": 550,
        "Power bank": 250, "Bluetooth speaker": 125, "USB-C cable": 625}
regions = ["North", "South", "East", "West"]
months = pd.date_range("2025-01-01", periods=24, freq="MS")

# 1. Synthetic sales with a festive-season lift and random stockouts
rows = []
for product, level in base.items():
    for region in regions:
        for m in months:
            season = 1.2 if m.month in (10, 11) else 1.0
            out = int(rng.integers(3, 10)) if rng.random() < 0.06 else 0
            units = round(level * season * rng.normal(1, 0.08) * (1 - out / 30))
            rows.append((m, product, region, units, out))
raw = pd.DataFrame(rows, columns=["month", "product", "region", "units", "stockout_days"])
raw["units"] = raw["units"].astype(float)

# 2. Add deliberate errors
idx = rng.choice(raw.index, 45, replace=False)
raw.loc[idx[:20], "units"] = np.nan
raw.loc[idx[20:25], "units"] *= -1
raw.loc[idx[25:30], "units"] *= 10
raw.loc[idx[30:], "region"] = raw.loc[idx[30:], "region"].str.lower() + " "
raw = pd.concat([raw, raw.sample(15, random_state=1)], ignore_index=True)
raw.to_csv("sales_raw.csv", index=False)

# 3. Clean
df = raw.copy()
df["region"] = df["region"].str.strip().str.title()
dupes = int(df.duplicated(["month", "product", "region"]).sum())
df = df.drop_duplicates(["month", "product", "region"])
negative = int((df.units < 0).sum())
df["units"] = df.units.abs()
keys = ["product", "region"]
df = df.sort_values(keys + ["month"]).reset_index(drop=True)
median = df.groupby(keys).units.transform("median")
outliers = df.units > 3 * median
df.loc[outliers, "units"] = np.nan
missing = int(df.units.isna().sum()) - int(outliers.sum())
# fill gaps using earlier months only, so the test sees no future data
past = df.groupby(keys).units.transform(lambda s: s.shift().rolling(6, min_periods=1).median())
df["units"] = df.units.fillna(past).fillna(median).round()
df.to_csv("sales_clean.csv", index=False)
print(f"Removed duplicates: {dupes}\nFixed negatives: {negative}\n"
      f"Replaced outliers: {int(outliers.sum())}\nFilled missing: {missing}")

# 4. Backtest: predict each of the last 6 months from earlier months
df["demand"] = df.units / (1 - df.stockout_days / 30)
total = df.groupby(["product", "month"])[["demand", "units"]].sum().reset_index()
g = total.groupby("product").demand
total["six_month_avg"] = g.transform(lambda s: s.shift().rolling(6).mean())
total["last_month"] = g.shift()
test = total[total.month >= months[-6]]
for name in ["six_month_avg", "last_month"]:
    err = (test[name] - test.demand).abs().sum() / test.demand.sum() * 100
    print(f"Forecast error (WAPE), {name}: {err:.1f}%")
