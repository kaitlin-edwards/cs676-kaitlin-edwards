# AI Running Coach: Example Transcripts

Sessions with `agent.py` (Claude + linear regression model trained on Boston
2015-2016). Lines starting with `[calling model: ...]` show the agent calling
the model as a tool, with the inputs it pulled from the runner's question.

---

## Session 1: Full details given, then a follow-up

*Dec 13, 2026*

**You:** I'm 32, female, and ran my half in 2:01. What can I expect?

`[calling model: {'age': 32, 'gender': 'F', 'half_split': '2:01:00'}]`

**Coach:** Based on your 2:01 half, the model predicts a finish of about **4:16**.

- **Typical error:** The average miss is about 9 minutes. Half of runners finish within about 7 minutes of their prediction. So a realistic range is roughly 4:07 to 4:25.
- **Riegel comparison:** The Riegel formula gives 4:12. That is about 4 minutes faster than the model. Riegel assumes you hold the same effort over the full distance. The model is trained on real Boston results, where most runners slow down in the second half.
- **Model bias:** On 2017 results the model ran about 3 minutes optimistic. Treat 4:16 as a good-day estimate rather than a safe one.

If you pace the second half evenly and fuel well, you could land closer to the Riegel time. Boston's course is hilly, so a slowdown late in the race is common.

**You:** I ran my half in 1hr 30 mins, what should I finish in?

`[calling model: {'age': 32, 'gender': 'F', 'half_split': '1:30:00'}]`

**Coach:** Using the same details as before (32, female), a 1:30 half gives a predicted finish of about **3:06**.

- **Typical error:** The average miss is about 9 minutes. Half of runners finish within about 7 minutes of the prediction. A realistic range is roughly 2:57 to 3:15.
- **Riegel comparison:** Riegel gives 3:08, which is about 1.5 minutes slower than the model. The two estimates are very close.
- **Model bias:** On 2017 results the model ran about 3 minutes optimistic. A finish nearer 3:09 wouldn't be surprising.

The two estimates agree more closely here than they did for the 2:01 half. That suggests a runner at this level tends to hold pace well over the second half.

If that 1:30 was a different age or gender than you gave earlier, tell me and I'll rerun it.

**Observations**
- The agent called the model both times instead of estimating on its own.
- In the follow-up, it reused age and gender from earlier in the conversation and said so.
- It understood "1hr 30 mins" and converted it to `1:30:00` for the tool.
- The ranges (e.g. 4:07 to 4:25) are Claude's own arithmetic (prediction ± average error), not model output.

---

## Session 2: Missing details

*Dec 13, 2026 (fresh session)*

**You:** I ran a half in 1hr 30 mins. What should I expect?

*(no model call)*

**Coach:** Happy to help! To get a prediction, I need two more details:

1. **Your age**
2. **Your gender** (M or F)

Once I have those, I'll run your 1:30:00 half split through the model.

**You:** I'm male and ran a half in 1hr 30 mins

*(no model call)*

**Coach:** I still need your **age** to run the prediction. What is it?

**You:** I'm22

`[calling model: {'age': 22, 'gender': 'M', 'half_split': '1:30:00'}]`

**Coach:** **Predicted finish: about 3:11:20**

- **What it means:** Based on Boston Marathon results, runners your age and gender with a 1:30:00 half typically finish around 3:11. That's a slowdown of about 11 minutes in the second half, which is normal.
- **Typical error:** About 9 minutes on average. Half of runners land within about 7 minutes of the prediction. So a realistic range is roughly 3:02 to 3:20. The model ran about 3 minutes optimistic on 2017 results, so don't be surprised if you come in a bit slower.
- **Riegel comparison:** The Riegel formula gives 3:07:39, which is about 4 minutes faster than the model. Riegel doesn't account for the fade that many runners have in the second half. The model is built from real Boston results, and Boston's course is hilly.

If you pace the first half evenly and stay controlled, 3:10 or so is a sensible goal. Good luck!

**Observations**
- The agent asked for the missing details instead of guessing them, and only called the model once it had all three.
- It kept track of what it already had (the half split, then gender) across turns.
- It read "I'm22" correctly despite the missing space.
- The range (3:02 to 3:20) is again Claude's own prediction ± average error, not model output.

---

## Session 3: Question the model can't answer, then a very slow half

*Dec 13, 2026 (fresh session, before the tool fix)*

**You:** What's a good pace for a first marathon?

*(no model call)*

**Coach:** For a first marathon, the best pace is one you can hold steadily:

- **Start conservative.** Run the first 5 to 10 km a little slower than feels necessary. Going out too fast is the most common first-timer mistake.
- **Aim for even effort.** Your pace should feel comfortable and conversational for the first half. Save the hard effort for the last 10 km.
- **Base it on recent training.** Use your long runs and a recent race, like a half marathon, as a guide rather than a pace you hope to hit.
- **Focus on finishing strong.** For a first marathon, a smooth finish matters more than a particular time.

If you'd like a predicted finish time, tell me your **age**, **gender** and a recent **half-marathon time**. I'll run the prediction and compare it with the Riegel estimate.

**You:** I'm female, 42 years old and completed a half in 210 mins

`[calling model: {'age': 42, 'gender': 'F', 'half_split': '3:30:00'}]`

**Coach:** **Predicted finish: about 7:36:02**

- **What it means:** The model expects you to slow down in the second half, which is normal for a marathon. That puts your pace at roughly 10:50 per mile (6:44 per km).
- **Riegel comparison:** The Riegel formula gives 7:17:50, about 18 minutes faster. Riegel assumes a fairly even pace, so the model's slower figure allows for typical fade.
- **Typical error:** The average miss is about 9 minutes. Half of runners finish within about 7 minutes of their prediction. The model ran about 3 minutes optimistic on 2017 data, so your finish could come in slightly slower.

Your half time is a useful guide, but a steady, conservative start will matter more than any prediction. Also check the course time limit for your race, since many marathons have cutoffs. Would you like some tips on pacing or on run/walk strategies?

**Observations**
- For the general pacing question, the agent correctly did not call the model and did not invent a finish time.
- It converted "210 mins" to `3:30:00` for the tool.
- **Bug: the pace is wrong.** A 7:36 marathon is about 17:24 per mile (10:49 per km), not 10:50 per mile. The model's finish time was right, but Claude did the pace conversion itself and got it wrong.
- **Bug: no warning about the input.** Only 9 of the 53,183 training runners had a half slower than 3:20 (the slowest 1% start at about 2:41), so the model is extrapolating, but nothing told the runner.

---

## Session 4: The same slow half, after the tool fix

*Dec 13, 2026 (fresh session)*

**Fix:** `predict_finish` now returns the pace (per mile and per km), a likely
range based on the model's actual misses on training runners (10th to 90th
percentile: about 11 minutes faster to 13.5 minutes slower), and a warning when
the half split is slower than 99% of training runners. The system prompt tells
Claude to use only numbers returned by the tool and to pass on any warning.

**You:** I'm female, 42 years old and completed a half in 210 mins

`[calling model: {'age': 42, 'gender': 'F', 'half_split': '3:30:00'}]`

**Coach:** Based on a 3:30:00 half (your 210 minutes), the model predicts a marathon finish of **7:36:02**. That's about 17:24 per mile, or 10:48 per km.

- **Typical error:** For 80% of runners in the training data, the actual finish landed between 7:25:01 and 7:49:35. That's about 11 minutes faster to 13.5 minutes slower than the prediction.
- **Riegel comparison:** The Riegel estimate is 7:17:50, which is faster than the model's prediction. Riegel doesn't allow for the second half slowing down, and the model does.
- **Optimism:** On 2017 results, the model ran about 3 minutes optimistic. Your real time could come in slightly slower.

**Warning:** A 3:30:00 half is slower than 99% of the runners the model was trained on. That makes this prediction much less reliable than usual, so treat it as a rough guide.

If you'd like, I can run it again with a different half split. That could help you plan pacing for the first half.

**Observations**
- The pace is now correct (17:24 per mile), because it comes from the tool instead of Claude's arithmetic.
- The range comes from the model's real errors and is lopsided (more room to finish slower), which matches how runners actually miss: a few fade badly, almost nobody finishes far faster.
- The out-of-range warning is passed on clearly.
- Remaining limitation: Claude's wording of the range is still slightly loose, and the range itself is built mostly from faster runners, which is why the warning matters.
