"""Re-run the released savage-example.ipynb AUC and EOD searches and compare with its saved outputs.

The pipeline, metrics, sampling and search calls are the notebook's own cells (savage commit 1f787dd5).
The H2O-pipeline cell is skipped: it needs the h2o package and prints the same pattern and value.
Usage: replay_notebook.py <out_json>
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SAVAGE_DIR = os.path.join(HERE, "third_party", "savage")
sys.path.insert(0, SAVAGE_DIR)

import copy
import warnings

warnings.filterwarnings("ignore")
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import IterativeImputer
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

SAVED = {
    "clean_auc": 0.8248880584260958,
    "clean_eod": -0.1785319152947205,
    "auc_pattern": ["hours", "relationship", "Y"],
    "auc_worst": 0.6849320375075483,
    "auc_drop": 0.13995602091854753,
    "eod_pattern": ["gender", "Y"],
    "eod_worst": -0.46344409240728646,
    "eod_increase": 0.28491217711256595,
}


def main(out_path):
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_path}")
    os.chdir(SAVAGE_DIR)
    from load_dataset import load_adult
    from savage import run_beam_search

    sens_attr = "gender"
    X_train, X_test, y_train, y_test = load_adult()
    X_train = X_train.sample(frac=0.05, random_state=42)
    X_test = X_test.sample(frac=0.1, random_state=42)
    y_train = y_train.sample(frac=0.05, random_state=42)
    y_test = y_test.sample(frac=0.1, random_state=42)
    X_train_orig = copy.deepcopy(X_train).reset_index(drop=True)
    X_test_orig = copy.deepcopy(X_test).reset_index(drop=True)
    y_train, y_test = y_train.reset_index(drop=True), y_test.reset_index(drop=True)

    def pipeline(X_train, y_train, X_test):
        imputer = IterativeImputer(random_state=42)
        model = RandomForestClassifier(n_estimators=30, random_state=42)
        X_train_imputed = imputer.fit_transform(X_train)
        ss = StandardScaler()
        ss.fit(X_train_imputed)
        model.fit(ss.transform(X_train_imputed), y_train)
        return model.predict_proba(ss.transform(X_test))

    def auc(X_test, y_test, y_pred):
        return roc_auc_score(y_test, y_pred[:, 1])

    def eod(X_test, y_test, y_pred):
        return -abs(np.mean(y_pred[X_test[((X_test[sens_attr] == 1) & (y_test == 1))].index][:, 1]) -
                    np.mean(y_pred[X_test[((X_test[sens_attr] == 0) & (y_test == 1))].index][:, 1]))

    ours = {"n_train": int(X_train_orig.shape[0]), "n_test": int(X_test_orig.shape[0])}
    ours["clean_auc"] = auc(X_test_orig, y_test, pipeline(X_train_orig, y_train, X_test_orig))
    ours["clean_eod"] = eod(X_test_orig, y_test, pipeline(X_train_orig, y_train, X_test_orig))
    budget = int(X_train_orig.shape[0] * 0.1)
    ours["budget"] = budget

    t0 = time.time()
    r = run_beam_search(X_train_orig, X_test_orig, y_train, y_test, pipeline, auc, budget, top_k=1)[0]
    ours["auc_seconds"] = round(time.time() - t0, 2)
    ours["auc_pattern"], ours["auc_worst"] = list(r[0]), r[1]
    ours["auc_drop"] = ours["clean_auc"] - r[1]

    t0 = time.time()
    r = run_beam_search(X_train_orig, X_test_orig, y_train, y_test, pipeline, eod, budget, top_k=1)[0]
    ours["eod_seconds"] = round(time.time() - t0, 2)
    ours["eod_pattern"], ours["eod_worst"] = list(r[0]), r[1]
    ours["eod_increase"] = ours["clean_eod"] - r[1]

    ours = {k: (float(v) if isinstance(v, (float, np.floating)) else v) for k, v in ours.items()}
    compare = {k: {"saved": v, "ours": ours[k], "exact": bool(ours[k] == v)} for k, v in SAVED.items()}
    import optuna
    import pandas
    import sklearn
    record = {"saved_vs_ours": compare, "all_exact": all(c["exact"] for c in compare.values()), "ours": ours,
              "versions": {"python": sys.version.split()[0], "numpy": np.__version__, "pandas": pandas.__version__,
                           "sklearn": sklearn.__version__, "optuna": optuna.__version__}}
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({k: c["exact"] for k, c in compare.items()}))


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[1]))
