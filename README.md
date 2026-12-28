# SampleLab

I wanted to see how much it matters *how* you pick a survey sample. This script samples rows from a CSV, either completely at random or separately within each group (stratified), and compares the two.

## Running it

    pip install matplotlib
    python3 make_data.py
    python3 samplelab.py sample students.csv --strata year
    python3 samplelab.py simulate students.csv --value study_hours --strata year

Tests: `python3 -m unittest`

## What I got

The data is fake: 5,000 students whose average study hours go up each class year. I drew 357 of them 2,000 times with each method.

| Method | Typical error (RMSE, hours) | Intervals containing the true mean |
|---|---|---|
| Random | 0.277 | 94.8% |
| Stratified by year | 0.202 | 95.5% |

![histogram of both methods](comparison.png)

Stratifying had about 27% less error here. That's expected, since I made the years different on purpose. If the groups were similar it would barely help.

## What it doesn't do

- Blank values and people who don't respond aren't handled.
- Stratified samples are always proportional to group size.
- The default sample size formula is meant for proportions, not means.
- You can't load survey answers back in to analyze them yet.
