# Train Route Analysis & Journey Time Prediction

**Abhishek Pandey · Data Science Internship · Sysslan IT Solutions · Aug–Sep 2026**

[Interactive case study](https://abhi-portf.pages.dev/#train-route) · [Final notebook](Level_6.ipynb) · [Reproduction script](verify.py)

How much can distance and the number of station records tell us about a train’s scheduled journey time?

## RailSense AI · Advanced extension

[Open the app](https://railsense-ai.pages.dev/) · [Source and evaluation](./railsense-ai/) · [Portfolio](https://abhi-portf.pages.dev/#train-route)

I compared five models with grouped route splits and inferred day rollovers. XGBoost achieved 39.59 minutes test MAE across 2,207 train numbers. The original results below use a different duration target and split.

## Findings

Across 186,074 timetable records, I identified 11,113 train numbers and 8,147 station codes. CSMT had the most distinct train numbers (1,027), followed by KYN (828) and TNA (796). These counts describe timetable coverage, not passenger volume. Distance and the duration proxy had a Pearson correlation of 0.636.

| Held-out evaluation | Result |
| --- | ---: |
| Training / test train numbers | 8,890 / 2,223 |
| Constant training-median MAE | 211.54 min |
| Linear regression MAE | 152.22 min |
| Linear regression RMSE | 237.38 min |

The regression reduced mean absolute error by **28.0%** against the training-median benchmark on the same test split. This benchmark was added during portfolio review. An average miss of over two hours limits practical use.

## Walk through the notebooks

- [Level 1 · Dataset audit and route endpoints](Level_1.ipynb)
- [Level 2 · Time fields and feature engineering](Level_2.ipynb)
- [Level 3 · Station coverage and correlation](Level_3.ipynb)
- [Level 4 · Route and station visualizations](Level_4.ipynb)
- [Level 5 · Linear regression and evaluation](Level_5.ipynb)
- [Level 6 · Prediction function and actual vs predicted chart](Level_6.ipynb)

## Reproduce

Use an authorized copy of the internship CSV. Place it in this directory as `Dataset1.csv` for the notebooks. The script also accepts a file path. Required columns are Train_No, Station_Code, Distance, Departure_Time and Arrival_time. The source CSV is excluded from this publication.

```sh
python -m pip install -r requirements.txt
python verify.py "Dataset1.csv"
```

The script writes `evaluation.png`. Each notebook can run independently in Jupyter with the working directory set to this folder.

## Interpretation

Level 6 uses max minus min distance and counts all station rows, including endpoints. Level 1 subtracts one to count route segments. Preserve the input order within each train. The target is last arrival minus first departure, adding 24 hours for negative values. Six records have a zero target. A 26-hour journey can appear as two hours without calendar dates. The 80/20 split (seed 42) tests unseen train numbers, not necessarily unseen corridors. A stronger evaluation would use day offsets, verify station order and hold out entire corridors. This model does not predict live delays.
