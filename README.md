# Credit Card Default: MLOps Pipeline

**Objective:** I built a pipeline that predicts credit card default and automates every step from data checks to live monitoring.

## Problem

A lender wants to know which clients are likely to miss next month's payment, early enough to adjust limits or offer help. A model alone does not solve this. The data must be checked, experiments must be traceable, the chosen model must be served, and someone must notice when clients start to change.

## Data

[Default of Credit Card Clients](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients) from the UCI Machine Learning Repository (CC BY 4.0): 30,000 clients, 23 features, 22.1% defaults. The file is not stored here.

## Approach

I built the pipeline as eight Kedro stages. They run in sequence, and each can also run alone.

![The eight stages of the pipeline](figures/pipeline_diagram.png)

*Each stage is a separate module that feeds the next one.*

* **Data:** I set Great Expectations to stop the run if a check fails. I merged undocumented codes and removed 35 duplicates. I created features that describe repayment delay, credit use and repayment ratio, and stored them in Hopsworks.
* **Model:** I tuned three model families with Optuna, 15 trials each, recorded every run in MLflow and explained the winner with SHAP.
* **Operations:** I serve predictions with FastAPI and Docker, and watch for drift with Evidently plus PSI and PCA checks.

The base project layout came from an existing Kedro structure.

## Results

I compared the models on the **validation** set, and all scores below come from it. The pipeline does not report a separate test score.

| Model | ROC AUC | PR AUC | F1 | Accuracy |
|---|---|---|---|---|
| Gradient boosting (chosen) | 0.801 | 0.595 | 0.480 | 0.825 |
| Random forest | 0.799 | 0.599 | 0.556 | 0.776 |
| Logistic regression | 0.778 | 0.542 | 0.546 | 0.762 |

![Validation scores of the three models](figures/model_comparison.png)

*Gradient boosting and random forest are almost level on ROC AUC.*

![Drift score per feature](figures/drift_by_feature.png)

*On a batch I deliberately filled with older clients, the monitor flags age, marriage and education. On a normal batch it flags nothing.*

![Test coverage per stage](figures/test_coverage.png)

*19 unit tests cover 72% of the code, with the feature store stage the least covered.*

## Conclusions

* **Recent repayment behaviour matters most.** The latest repayment status is the strongest signal, followed by engineered features on payment delay. A lender can act on this without complex data.
* **The choice of model depends on the cost of mistakes.** Gradient boosting ranks clients slightly better, while random forest has a higher F1. If missing a defaulter is expensive, random forest or a lower decision threshold is a fair choice.
* **Monitoring pays off.** The drift check caught a change in the client mix that the model itself would not report.
* **Automation makes change safe.** A new model can be promoted or rolled back through the registry without rebuilding the service.

The full write up is in `report/mlops_report.pdf`.

## Tech stack

Python 3.13, Kedro, MLflow, Optuna, Great Expectations, Hopsworks, `scikit-learn`, SHAP, FastAPI, Docker, Evidently, Prefect, pytest

## How to run

1. Install the locked dependencies with `uv sync`, or use `pip install -r requirements.txt`.
2. Download the dataset from UCI and save it as `data/01_raw/default_of_credit_card_clients.xls`.
3. Run the whole pipeline with `kedro run`, or one stage with `kedro run --pipeline data_quality`.
4. Run the tests with `pytest`.
5. Start the API with `PYTHONPATH=serving uvicorn app.main:app --port 8000`. It needs a trained model, so run the pipeline first.

Hopsworks is optional. To use it, copy `conf/local/credentials.yml.template` to `conf/local/credentials.yml` and add your own key.
