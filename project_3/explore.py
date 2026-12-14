"""
Project 3: exploring the Boston Marathon 2015-2017 data before modeling.

Part 1 is a general look at the raw data (shape, columns, types, summary stats).
Part 2 checks four things the models and the agent rely on:
  1. Was 2017 slower than the training years?
  2. How much do runners slow down in the second half? (why Riegel is too fast)
  3. Does the half split matter more than age and gender?
  4. How rare are very slow half splits? (why the agent warns about them)

Run from project_3/:  uv run python explore.py
"""

from pathlib import Path

import pandas as pd

from baseline import to_minutes

DATA_DIR = Path(__file__).parent / "data"
YEARS = [2015, 2016, 2017]

# ---------------------------------------------------------------------------
# Part 1: general look at the raw data (2015)
# ---------------------------------------------------------------------------
raw = pd.read_csv(DATA_DIR / "marathon_results_2015.csv")

print("=== Raw 2015 data ===")
print(raw.head())
print("\nShape:", raw.shape)
print("\nColumns:", list(raw.columns))
print()
raw.info()
print("\nSummary stats (numeric columns):")
print(raw.describe())


# ---------------------------------------------------------------------------
# Part 2: cleaned data for all three years
# Same cleaning as models.py: age, gender, half split and finish in minutes,
# dropping runners with a missing time.
# ---------------------------------------------------------------------------
def load_year(year):
    df = pd.read_csv(DATA_DIR / f"marathon_results_{year}.csv")
    return pd.DataFrame({
        "year": year,
        "age": df["Age"],
        "female": (df["M/F"] == "F").astype(int),
        "half": to_minutes(df["Half"]),
        "finish": to_minutes(df["Official Time"]),
    }).dropna()


data = pd.concat([load_year(y) for y in YEARS], ignore_index=True)

# Second-half slowdown: minutes lost in the second half vs. the first.
# 0 means perfectly even pacing; Riegel's formula assumes finish = 2.085 x half,
# i.e. a second half about 8.5% slower than the first.
data["slowdown"] = (data["finish"] - data["half"]) - data["half"]
data["finish_to_half"] = data["finish"] / data["half"]

# 1. Was 2017 slower than the training years?
print("\n=== 1. Finish times by year (minutes) ===")
print(data.groupby("year")["finish"].describe()[["count", "mean", "50%"]].round(1))

# 2. How much do runners slow down in the second half?
print("\n=== 2. Second-half slowdown by year ===")
print(data.groupby("year")[["slowdown", "finish_to_half"]].median().round(2))
print(f"Riegel's formula assumes finish/half = {2 ** 1.06:.3f}")
print(f"Runners who ran an even or faster second half: "
      f"{(data['slowdown'] <= 0).mean():.1%}")

# 3. Does the half split matter more than age and gender?
print("\n=== 3. Correlation with finish time ===")
print(data[["half", "age", "female"]].corrwith(data["finish"]).round(2))

# 4. How rare are very slow half splits? (training years only)
train = data[data["year"] != 2017]
cutoff = train["half"].quantile(0.99)
print("\n=== 4. Very slow half splits (2015-2016) ===")
print(f"Slowest 1% of halves start at: {cutoff:.0f} min")
for minutes in [180, 200]:
    count = (train["half"] >= minutes).sum()
    print(f"Halves of {minutes}+ min: {count} of {len(train)} runners")
