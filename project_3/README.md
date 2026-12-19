# Marathon Finish-Time Predictor with an AI Coach

**CS676 Algorithms for Data Science · Kaitlin Edwards · Project 3**

## What It Does
This project predicts how long a runner will take to finish a marathon, using their age, gender and half-marathon split. A linear regression model trained on real Boston Marathon results makes the prediction, and a Claude agent sits on top of it as an AI running coach.

A runner can ask a question in plain language, such as "I'm 34, female, and ran my half in 1:52, what can I expect?", and the agent extracts the details, calls the model as a tool and explains the result. If a detail is missing, it asks for it instead of guessing.

## Why I Chose This Project
Runners often use Riegel's formula, a simple rule of thumb, to project a marathon time from a shorter race. I wanted to see whether a model trained on real results could improve on this, since most runners slow down in the second half of a marathon. I also wanted the AI part to be meaningful, so rather than letting a language model guess a finish time, the agent gets its predictions from the trained model.

## Data
I used the Boston Marathon 2015–2017 results dataset from Kaggle, which has about 26,500 runners per year with their age, gender, 5K split times and official finish time. I trained on 2015 and 2016 (53,183 runners) and held out 2017 (26,393 runners) as the test set. Times were converted from H:MM:SS text to minutes, and runners missing a half split or finish time were dropped.

## Approach
Exploration (explore.py): I examined the data before modeling and the half split was by far the strongest predictor of finish time (correlation 0.95, against 0.22 for age and 0.25 for gender). Almost every runner slowed down in the second half, with only 4.5% running an even or faster second half. The median finish-to-half ratio also increased from 2.07 in 2015 to 2.13 in 2017, while Riegel's formula assumes 2.085. Weather could be a factor: 2015 was cold and rainy, while 2016 and 2017 were warmer.

Baseline (baseline.py): I applied Riegel's formula, T2 = T1 × (D2 / D1)^1.06, to each 2017 runner's half split to establish a baseline for the models.

Models (models.py): I compared linear regression and a decision tree, both using age, gender and half split. I selected the tree's depth using 5-fold cross-validation on the training years, then evaluated it on the 2017 test set. I also trained a pre-race linear regression using only age and gender to measure how much the half split improves predictions.

AI coach (agent.py): The linear regression is wrapped in a predict_finish tool and connected to Claude through the Anthropic API. The tool returns the predicted finish, pace per mile and km, a likely range based on training errors, a Riegel estimate for comparison, and a warning when the half split is outside the training data. Claude is instructed to use the tool for predictions, ask for missing details and rely on the numbers it returns.

## Results
All errors are mean absolute error (MAE) in minutes on the 2017 test set.

| Model | Features | 2017 MAE (min) |
| --- | --- | --- |
| Linear regression (pre-race) | age, gender | 29.4 |
| Riegel's formula | half split | 10.6 |
| Decision tree (depth 8) | age, gender, half split | 9.39 |
| Linear regression | age, gender, half split | 9.35 |

Both models beat Riegel's formula, and the half split matters more than age and gender: leaving it out triples the error (29.4 vs 9.35 minutes). Linear regression edged out the decision tree and is simpler to explain, so I used it for the agent.

The tree's cross-validation error (about 8.3 minutes at depths 6–8) was lower than its 2017 test error, and all models predicted 2017 runners about 3 minutes too fast, because runners in 2017 slowed down more in the second half than runners in the training years did

The agent's behaviour is demonstrated in transcripts.md. It called the model when it had the required details, asked for missing age or gender instead of guessing, and did not call the model for general pacing questions.

Testing also exposed an important problem: when given a 3:30 half split, the model correctly predicted a 7:36 finish, but Claude calculated the pace itself and returned 10:50 per mile instead of 17:24. It also failed to warn that the half split was far outside the training data. This was fixed by moving the calculations into the tool, which now returns the pace, likely range and out-of-range warning. Sessions 3 and 4 of the transcripts show the same question before and after the fix.

## How to Run
The project uses Python 3.14 and uv. Dependencies are listed in the repository's pyproject.toml. From the repository root:

```powershell
uv sync
cd project_3
uv run python explore.py     # exploration and summary stats
uv run python baseline.py    # Riegel baseline on 2017
uv run python models.py      # linear regression and decision tree
```

The AI coach requires an Anthropic API key, set as an environment variable (never committed to the repo). On Windows PowerShell:


```powershell
$env:ANTHROPIC_API_KEY = "your-key-here"
uv run python agent.py
```

## Project Files 

| File | What it does |
| --- | --- |
| explore.py | Summary stats and data exploration |
| baseline.py | Scores Riegel's formula on 2017 |
| models.py | Trains and compares linear regression and a decision tree |
| agent.py | The AI running coach, using the model as a tool for Claude |
| transcripts.md | Example coach sessions and observations |
| data/ | Boston Marathon 2015–2017 results from Kaggle |

## Conclusions and Limitations
A linear regression using age, gender and half split beats Riegel's formula by about 1.2 minutes on average, although the typical error is still around 9 minutes. These three features can't predict who will fade badly in the second half, so changing the model type alone is unlikely to make a major difference.

The model is trained only on Boston, a hilly course with qualified runners, so predictions for slower runners or flatter courses may be less reliable. The model also can't account for race-day conditions that change from year to year, which may explain why the amount of second-half slowdown varied between 2015 and 2017.

## Reflection
The biggest lesson was that a model being right isn't enough if the system around it handles its output badly. My regression gave the correct finish time for a 3:30 half, but the agent did its own calculations on top of it and gave a pace that was wrong by more than six minutes per mile. Moving every calculation into the tool fixed it, and it showed me why the AI layer needs to rely on the model rather than reason on its own.

I also learned that cross-validation needs the data to be shuffled first. The results files are sorted by finish place, so my first cross-validation put only fast or only slow runners in each fold, which inflated the error and picked the wrong tree depth. Exploring the data also explained why every model was about 3 minutes too optimistic on 2017: runners that year slowed down more than in the training years. 

In future, including additional time points, such as the 30K and 35K splits, would help to improve predictions, particularly for the second half of the race where runners typically slow down.
