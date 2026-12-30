# RailSense AI
[Open dashboard](https://railsense-ai.pages.dev/) · [Try the API](https://railsense-ai.pages.dev/api/predict?km=191&stations=5)

Abhishek Pandey | Independent extension of my Sysslan IT Solutions internship study

Search 11,113 train numbers, inspect timetable coverage for 8,147 station codes, find direct services and compare full-route journey estimates. The schematic shows station order and cumulative distance. No GPS or real-time operations feed is used. The Report button exports the current predictor inputs and results as text.

[Portfolio case study](https://abhi-portf.pages.dev/#train-route) · [Original internship notebooks](../)

## Evaluation

I ordered 186,074 records by station sequence within each train number. Each consecutive leg and intermediate dwell uses the forward clock difference modulo 24 hours. This captures repeated midnight crossings but cannot recover missing whole days between events. The training script filters sequence gaps, decreasing distance, implausible speeds, dwells over three hours and legs over twelve hours. 219 journeys are excluded from fitting. Their records remain searchable. Predictions for extreme or unusual scenarios are extrapolations.

Distance and count of station records including endpoints are the only features. Both directions for each endpoint pair stay together. Split seed 42. Select by validation MAE on 1,729 trains after fitting on 6,958, then refit on 8,687 and evaluate on 2,207 held-out trains. Metrics in minutes except R².

| Model | Validation MAE | Test MAE | Test RMSE | R² |
|---|---:|---:|---:|---:|
| Linear regression | 53.87 | 52.54 | 80.24 | .984 |
| Decision tree | 44.75 | 45.58 | 83.42 | .983 |
| Random forest | 40.71 | 41.06 | 74.76 | .986 |
| Gradient boosting | 39.80 | 40.88 | 73.02 | .987 |
| XGBoost | 38.90 | 39.59 | 74.67 | .986 |

The earlier notebooks used a different target and split. Scores are not directly comparable. The test measures reconstructed timetable times, not observed trips or delays.

## Run and rebuild

The downloadable release contains web assets and model files. Run python -m http.server 8000 -d web for a static preview. Cloudflare Pages serves the React frontend with browser inference and a separate JS Worker endpoint at /api/predict?km=191&stations=5. The five numeric outputs follow the models array order. The optional FastAPI service uses Python estimators. Only load pickle files you trust.

For a code-only checkout, supply the authorized internship Dataset1.csv, and place an Inter variable font at web/inter.woff2 or use the Arial fallback. Run from this folder with Python 3.12 and Node 22.

    python -m pip install -r requirements.txt
    python train.py Dataset1.csv
    python art.py
    npm install
    npm run build
    npm test
    uvicorn api:api --port 8000

Open /docs for the Python API. Optional PostgreSQL storage for /api/trains/{number} uses DATABASE_URL and python import_pg.py. Without that variable the server uses web/data.gz. PostgreSQL and FastAPI are not required on Cloudflare. verify.mjs reports maximum absolute error between exported predictions and Python for all test trains. Do not use this demo for bookings.
