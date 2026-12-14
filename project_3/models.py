import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error

from baseline import to_minutes



def load_year(year):
    df = pd.read_csv(f"data/marathon_results_{year}.csv")
    return pd.DataFrame({
        "age": df["Age"],
        "half": to_minutes(df["Half"]),
        "finish": to_minutes(df["Official Time"]),
        "female": (df["M/F"] == "F").astype(int),
    }).dropna()

train = pd.concat([load_year(2015), load_year(2016)], ignore_index=True)
test = load_year(2017)
print(train.shape, test.shape)

# two feature sets we know before the race vs at halfway
feature_sets = {
    "pre_race": ["age", "female"],
    "halfway": ["age", "female", "half"],
}

for name, features in feature_sets.items():
    model = LinearRegression()
    model.fit(train[features], train["finish"])
    predictions = model.predict(test[features])
    mae = mean_absolute_error(test["finish"], predictions)
    print(f"{name} MAE: {mae:.2f} minutes")


from sklearn.model_selection import cross_val_score
from sklearn.tree import DecisionTreeRegressor
from sklearn.model_selection import KFold

features = ["age", "female", "half"]

# Several depths w/ 5-fold cross validation on training set years only
# Shuffle first: the CSVs are sorted by finish place, so unshuffled folds
# would each hold a narrow band of finish times
kf = KFold(n_splits=5, shuffle=True, random_state=0)

print("\nDecision tree depth search (5-fold CV on 2015+2016):")
best_depth, best_cv = None, float("inf")
for depth in [2, 4, 6, 8, 10, 12]:
    tree = DecisionTreeRegressor(max_depth=depth, random_state=0)
    scores = cross_val_score(tree, train[features], train["finish"],
                             cv=kf, scoring="neg_mean_absolute_error")

    cv_mae = -scores.mean()
    print(f"Depth {depth:2d}: CV MAE = {cv_mae:.2f} minutes")
    if cv_mae < best_cv:
        best_depth, best_cv = depth, cv_mae

# Score only the chosen depth on 2017
tree = DecisionTreeRegressor(max_depth=best_depth, random_state=0)
tree.fit(train[features], train["finish"])
test_mae = mean_absolute_error(test["finish"], tree.predict(test[features]))
print(f"\nDecision tree (halfway, depth {best_depth}): 2017 MAE: {test_mae:.2f} minutes")