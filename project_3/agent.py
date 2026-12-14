"""
Project 3: AI running coach.
A Claude agent that answers finish-time questions by calling the
linear regression model trained on Boston 2015-2016.

Run from project_3/:  uv run python agent.py
"""

from pathlib import Path

import pandas as pd
from sklearn.linear_model import LinearRegression

from baseline import to_minutes

DATA_DIR = Path(__file__).parent / "data"
FEATURES = ["age", "female", "half"]


def load_year(year):
    df = pd.read_csv(DATA_DIR / f"marathon_results_{year}.csv")
    return pd.DataFrame({
        "age": df["Age"],
        "female": (df["M/F"] == "F").astype(int),
        "half": to_minutes(df["Half"]),
        "finish": to_minutes(df["Official Time"]),
    }).dropna()


# Train once at startup (takes about a second)
train = pd.concat([load_year(2015), load_year(2016)], ignore_index=True)
model = LinearRegression().fit(train[FEATURES], train["finish"])

# How far off the model was on training runners (actual minus predicted).
# The middle 80% of these misses gives a realistic range for a new runner.
residuals = train["finish"] - model.predict(train[FEATURES])
LOW_MISS, HIGH_MISS = residuals.quantile([0.10, 0.90])

# Half splits slower than this were very rare in training (slowest 1%)
SLOW_HALF_LIMIT = train["half"].quantile(0.99)


def format_time(minutes):
    """Turn 233.5 into '3:53:30'."""
    total_seconds = round(minutes * 60)
    h, rem = divmod(total_seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}"

def format_pace(minutes):
    """Turn 9.25 into '9:15'."""
    total_seconds = round(minutes * 60)
    m, s = divmod(total_seconds, 60)
    return f"{m}:{s:02d}"


def predict_finish(age, gender, half_split):
    """The tool Claude will call. half_split is a string like '1:52:00'."""
    half = to_minutes(pd.Series([half_split]))[0]
    if pd.isna(half):
        return {"error": f"Couldn't read half split '{half_split}'. Use H:MM:SS."}

    row = pd.DataFrame([[age, int(gender.upper() == "F"), half]], columns=FEATURES)
    predicted = model.predict(row)[0]
    riegel = half * 2 ** 1.06

    result = {
        "predicted_finish": format_time(predicted),
        "likely_range": f"{format_time(predicted + LOW_MISS)} to "
                        f"{format_time(predicted + HIGH_MISS)}",
        "range_meaning": "For 80% of training runners, the actual finish fell within "
                         "this much of the model's prediction (11 min faster to "
                         "13.5 min slower).",
        "pace_per_mile": format_pace(predicted / 26.2188),
        "pace_per_km": format_pace(predicted / 42.195),
        "riegel_estimate": format_time(riegel),
        "note": "The model ran about 3 minutes optimistic on 2017 results.",
    }
    if half > SLOW_HALF_LIMIT:
        result["warning"] = (
            f"A {half_split} half is slower than 99% of the runners the model was "
            "trained on, so this prediction is much less reliable."
        )
    return result


import anthropic

client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment

# Describes the tool to Claude: its name, what it does, and its inputs
TOOLS = [{
    "name": "predict_finish",
    "description": "Predict a runner's marathon finish time from their age, gender "
                   "and half-marathon split, using a model trained on Boston "
                   "Marathon 2015-2016 results.",
    "input_schema": {
        "type": "object",
        "properties": {
            "age": {"type": "integer", "description": "Runner's age in years"},
            "gender": {"type": "string", "enum": ["M", "F"]},
            "half_split": {"type": "string", "description": "Half split as H:MM:SS, e.g. 1:52:00"},
        },
        "required": ["age", "gender", "half_split"],
    },
}]

SYSTEM = (
    "You are a friendly running coach. When a runner asks about their marathon "
    "finish time, always use the predict_finish tool; never estimate a time "
    "yourself. If their age, gender or half split is missing, ask for it. "
    "Explain the prediction in plain language, mention the typical error, and "
    "compare it with the Riegel estimate. Keep answers short."
    " Only use numbers returned by the tool; never calculate ranges, paces or "
    "times yourself. If the tool returns a warning, tell the runner."
)


def chat():
    messages = []
    print("AI running coach (type 'quit' to exit)\n")
    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in ("quit", "exit"):
            break
        messages.append({"role": "user", "content": user_input})

        # Keep calling Claude until it gives a final answer instead of a tool call
        while True:
            response = client.messages.create(
                model="claude-sonnet-5-5",
                max_tokens=1024,
                system=SYSTEM,
                tools=TOOLS,
                messages=messages,
            )
            messages.append({"role": "assistant", "content": response.content})

            if response.stop_reason != "tool_use":
                break

            # Run each tool call Claude asked for and send the results back
            results = []
            for block in response.content:
                if block.type == "tool_use":
                    print(f"  [calling model: {block.input}]")
                    output = predict_finish(**block.input)
                    results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": str(output),
                    })
            messages.append({"role": "user", "content": results})

        text = "".join(b.text for b in response.content if b.type == "text")
        print(f"\nCoach: {text}\n")


if __name__ == "__main__":
    chat()