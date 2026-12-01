# Marathon Finish-Time Predictor with an AI Coach

**CS676 Algorithms for Data Science · Kaitlin Edwards · Project 3 Proposal**

## Description

This project predicts how long a runner will take to finish a marathon. Using real
Boston Marathon results, I'll train a model that estimates finish time from a runner's
age, gender, and half-marathon split. I'll then add a small AI agent built on Claude, so a
runner can ask a question in plain language (for example, "I'm 34, female, and ran my half
in 1:52, what can I expect?") and get an answer that comes from the model.

## Objectives and Goals

The main goal is to build a model that predicts marathon finish times more accurately
than Riegel's formula, a common rule of thumb runners use. The second goal is to build an
agent that uses that model to answer runners' questions, instead of guessing a number on
its own.

## Planned Approach and Technologies

I'll use the Boston Marathon 2015–2017 results dataset from Kaggle, training on 2015 and
2016 and testing on 2017. I'll compare Riegel's formula with a linear regression and a
decision tree, using cross-validation, and measure each by its average error in minutes.
Once the model works, I'll connect it to Claude as a tool, so the agent calls the model
whenever it needs a prediction. The project uses Python, pandas, scikit-learn, and the
Anthropic Claude API.

## Expected Outcomes

I expect the machine learning models to beat Riegel's formula, and predictions that use
the half-marathon split to be much more accurate than ones based on age and gender alone.
The final result will be a working model, a simple agent that answers finish-time
questions, and a short write-up of the results and what I learned.

## Initial Progress

I downloaded the Boston Marathon 2015–2017 dataset from Kaggle and added it to the
repository. I then wrote `baseline.py`, which loads the 2017 results, converts the time
columns to minutes, and scores Riegel's formula as a baseline using each runner's
half-marathon split. Across 26,393 runners, Riegel's formula had a mean absolute error of
10.6 minutes (median 6.8 minutes), and only 39.2% of predictions were within 5 minutes of
the actual finish. On average it predicted runners would finish 7.7 minutes faster than
they did, which suggests most runners slow down in the second half. The gap between the
mean and median error shows a small group of runners who slowed down dramatically, where the
worst case ran a 99-minute half but finished in 407 minutes. These are the numbers my
models will need to beat.
