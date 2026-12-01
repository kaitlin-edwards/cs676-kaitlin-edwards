"""
Project 3 baseline: how well does Riegel's formula predict Boston 2017 finish times?

Riegel's formula is the rule of thumb runners use to project a race time from a
shorter race: T2 = T1 * (D2 / D1) ** 1.06. Here T1 is a runner's half-marathon split,
so the prediction is the marathon time they "should" run if they held their effort.
Any model built later in this project has to beat these numbers to be worth using.

Run from the repo root:  uv run python project_3/baseline.py
"""

from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------------------
# Settings
# The data folder is found relative to this file, so the script works no matter
# which folder it is run from. The two distances are in kilometres; only their
# ratio matters to Riegel's formula, which is exactly 2 for half vs. full.
# ---------------------------------------------------------------------------
DATA_DIR = Path(__file__).parent / "data"
TEST_FILE = DATA_DIR / "marathon_results_2017.csv"
HALF_KM = 21.0975
MARATHON_KM = 42.195
RIEGEL_EXPONENT = 1.06


def to_minutes(series: pd.Series) -> pd.Series:
    """Convert "H:MM:SS" strings to minutes; anything unparseable becomes NaN.

    The dataset stores times as text like "2:09:37", and uses "-" when a split
    was not recorded (a missed timing mat). pd.to_timedelta turns valid strings
    into durations and, with errors="coerce", turns "-" into NaT instead of
    crashing, which we then drop as missing.
    """
    return pd.to_timedelta(series, errors="coerce").dt.total_seconds() / 60


def main() -> None:
    # -----------------------------------------------------------------------
    # Load and clean
    # Only the columns the baseline needs are kept. Rows missing either the half
    # split or the official finish are dropped, since neither a prediction nor
    # an error can be computed for them. The count dropped is printed so the
    # cleaning step is visible rather than silent.
    # -----------------------------------------------------------------------
    df = pd.read_csv(TEST_FILE)
    df = pd.DataFrame({
        "age": df["Age"],
        "gender": df["M/F"],
        "half": to_minutes(df["Half"]),
        "finish": to_minutes(df["Official Time"]),
    })
    before = len(df)
    df = df.dropna(subset=["half", "finish"])
    print(f"Runners in 2017 file : {before}")
    print(f"Dropped (missing time): {before - len(df)}")
    print(f"Runners evaluated    : {len(df)}\n")

    # -----------------------------------------------------------------------
    # Riegel prediction and errors
    # Error is predicted minus actual, so a negative mean error means the
    # formula predicts runners finishing faster than they really do, which is
    # what we'd expect if most people slow down in the second half.
    # -----------------------------------------------------------------------
    df["predicted"] = df["half"] * (MARATHON_KM / HALF_KM) ** RIEGEL_EXPONENT
    df["error"] = df["predicted"] - df["finish"]
    abs_err = df["error"].abs()

    # -----------------------------------------------------------------------
    # Report
    # MAE is the headline number, the same idea as Project 1's evaluate.py but
    # in minutes. "Within 5 minutes" is the share of runners a pacing plan
    # would serve well. Worst error and its runner show where the formula
    # breaks down most badly.
    # -----------------------------------------------------------------------
    worst = df.loc[abs_err.idxmax()]
    print("Riegel's formula on Boston 2017 (half split -> finish)")
    print(f"  Mean absolute error : {abs_err.mean():.1f} min")
    print(f"  Median abs error    : {abs_err.median():.1f} min")
    print(f"  Within 5 minutes    : {(abs_err <= 5).mean():.1%}")
    print(f"  Mean signed error   : {df['error'].mean():+.1f} min "
          "(negative = predicts too fast)")
    print(f"  Worst single error  : {abs_err.max():.1f} min "
          f"(half {worst['half']:.0f} min, finished {worst['finish']:.0f} min)")


if __name__ == "__main__":
    main()
