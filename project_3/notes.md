# Project 3 notes

## Dec 4 — Baseline
Riegel's formula on 2017: MAE 10.6 min, 39.2% within 5 min, predicts 7.7 min too fast.

## - Models.py
2015 summary
PS C:\Users\kaitl\Documents\cs676-kaitlin-edwards\project_3> uv run python models.py
   Unnamed: 0 Bib                   Name  Age M/F  ... Proj Time Official Time  Overall  Gender  Division
0           0   3         Desisa, Lelisa   25   M  ...         -       2:09:17        1       1         1
1           1   4  Tsegay, Yemane Adhane   30   M  ...         -       2:09:48        2       2         2
2           2   8         Chebet, Wilson   29   M  ...         -       2:10:22        3       3         3
3           3  11       Kipyego, Bernard   28   M  ...         -       2:10:47        4       4         4
4           4  10          Korir, Wesley   32   M  ...         -       2:10:49        5       5         5

[5 rows x 25 columns]
(26598, 25)
['Unnamed: 0', 'Bib', 'Name', 'Age', 'M/F', 'City', 'State', 'Country', 'Citizen', 'Unnamed: 9', '5K', '10K', '15K', '20K', 'Half', '25K', '30K', '35K', '40K', 'Pace', 'Proj Time', 'Official Time', 'Overall', 'Gender', 'Division']
<class 'pandas.DataFrame'>
RangeIndex: 26598 entries, 0 to 26597
Data columns (total 25 columns):
 #   Column         Non-Null Count  Dtype
---  ------         --------------  -----
 0   Unnamed: 0     26598 non-null  int64
 1   Bib            26598 non-null  str  
 2   Name           26598 non-null  str  
 3   Age            26598 non-null  int64
 4   M/F            26598 non-null  str  
 5   City           26598 non-null  str  
 6   State          24047 non-null  str  
 7   Country        26598 non-null  str  
 8   Citizen        1064 non-null   str  
 9   Unnamed: 9     67 non-null     str  
 10  5K             26598 non-null  str  
 11  10K            26598 non-null  str  
 12  15K            26598 non-null  str  
 13  20K            26598 non-null  str  
 14  Half           26598 non-null  str  
 15  25K            26598 non-null  str  
 16  30K            26598 non-null  str  
 17  35K            26598 non-null  str  
 18  40K            26598 non-null  str  
 19  Pace           26598 non-null  str  
 20  Proj Time      26598 non-null  str  
 21  Official Time  26598 non-null  str  
 22  Overall        26598 non-null  int64
 23  Gender         26598 non-null  int64
 24  Division       26598 non-null  int64
dtypes: int64(5), str(20)
memory usage: 5.1 MB
None
         Unnamed: 0           Age       Overall        Gender      Division
count  26598.000000  26598.000000  26598.000000  26598.000000  26598.000000
mean   13298.500000     42.144823  13299.500000   6711.791263   1654.040417
std     7678.325566     11.294531   7678.325566   3944.254734   1477.112437
min        0.000000     18.000000      1.000000      1.000000      1.000000
25%     6649.250000     33.000000   6650.250000   3325.250000    518.000000
50%    13298.500000     42.000000  13299.500000   6650.000000   1205.000000
75%    19947.750000     50.000000  19948.750000   9974.750000   2268.000000
max    26597.000000     82.000000  26598.000000  14581.000000   6004.000000
PS C:\Users\kaitl\Documents\cs676-kaitlin-edwards\project_3> 

## Linear Regression Model
uv run python models.py
(53183, 4) (26393, 4)
pre_race MAE: 29.36 minutes
halfway MAE: 9.35 minutes
PS C:\Users\kaitl\Documents\cs676-kaitlin-edwards\project_3> 

## Decision Tree Model
 uv run models.py
(53183, 4) (26393, 4)
pre_race MAE: 29.36 minutes
halfway MAE: 9.35 minutes

Decision tree depth search (5-fold CV on 2015+2016):
Depth  2: CV MAE = 15.07 minutes
Depth  4: CV MAE = 10.41 minutes
Depth  6: CV MAE = 9.81 minutes
Depth  8: CV MAE = 9.81 minutes
Depth 10: CV MAE = 10.10 minutes
Depth 12: CV MAE = 10.56 minutes

Decision tree (halfway, depth 6): 2017 MAE: 9.45 minutes
PS C:\Users\kaitl\Documents\cs676-kaitlin-edwards\project_3> 

At depth 2 the tree is too simple and misses patterns (15.1 min). Error drops to its lowest at depth 6–8 (9.8 min). Past that it climbs again (10.6 min at depth 12), because the tree starts memorizing the training runners, i.e. overfitting



## All results
Model (halfway)             2017 MAE
Riegel's formula	        10.6 min
Decision tree (depth 6)     9.45 min
Linear regression           9.35 min

Liner Regression performs best, but both models beat Riegel's formula 

# updated results

Model	2017 MAE
Riegel	10.6
Decision tree (depth 8)	9.39
Linear regression	9.35

## Cross-validation fix (Dec 13)

**Problem:** The CSVs are sorted by finish place (winner first). `cv=5` in
`cross_val_score` splits rows in order without shuffling, so each fold was a
narrow band of finish times (e.g. only the fastest runners). The tree was
always tested on speeds it hadn't trained on, which inflated CV error and
could pick the wrong depth.

**Fix:** In `models.py`, added `KFold(n_splits=5, shuffle=True, random_state=0)`
and passed it as `cv=kf` in the depth search. `random_state=0` keeps results
reproducible. The 2017 test was already correct and didn't change.

**Effect:**
- CV MAE dropped from ~9.8 to ~8.3 min
- Best depth changed from 6 to 8
- Tree 2017 MAE: 9.45 → 9.39 min

**Why 2017 error (9.4) > CV error (8.3):** CV tests on the same years as training;
2017 runners slowed down more in the second half (all models ~3 min too fast).

**Side issue:** OpenBLAS memory error on Windows. Fixed by running
`$env:OPENBLAS_NUM_THREADS = "1"` before `uv run`.

PS C:\Users\kaitl\Documents\cs676-kaitlin-edwards\project_3> $env:OPENBLAS_NUM_THREADS = "1"
>> uv run python models.py
(53183, 4) (26393, 4)
pre_race MAE: 29.36 minutes
halfway MAE: 9.35 minutes

Decision tree depth search (5-fold CV on 2015+2016):
Depth  2: CV MAE = 13.40 minutes
Depth  4: CV MAE = 8.89 minutes
Depth  6: CV MAE = 8.36 minutes
Depth  8: CV MAE = 8.33 minutes
Depth 10: CV MAE = 8.54 minutes
Depth 12: CV MAE = 8.92 minutes

Decision tree (halfway, depth 8): 2017 MAE: 9.39 minutes
PS C:\Users\kaitl\Documents\cs676-kaitlin-edwards\project_3> 

