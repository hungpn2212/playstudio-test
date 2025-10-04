#!/usr/bin/env python3
"""
train.py

Train a RandomForestClassifier on the generated CSV and save a sklearn Pipeline.

- Preprocessing: OneHotEncoder for categorical, StandardScaler for numeric
- Model: RandomForestClassifier
- Outputs metrics and saves model to disk via joblib

Usage:
  python train.py --data fake_users.csv --out model_rf.pkl
"""
import argparse
import joblib
import pandas as pd
from typing import Optional
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, roc_auc_score, classification_report
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier
from collections import Counter

def main(data_path: str, out_path: str, n_estimators: int, max_depth: Optional[int], random_state: int) -> None:
    df = pd.read_csv(data_path)

    # Columns
    target = "is_fraud"
    cat_cols = ["platform", "os_version", "ua_channel", "country"]

    X = df[cat_cols]
    y = df[target].astype(int)

    # Class balance
    counts = Counter(y)
    total = sum(counts.values())
    print("Label distribution:", {k: f"{v} ({v/total:.2%})" for k, v in counts.items()})

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=random_state, stratify=y
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
        ]
    )

    clf = RandomForestClassifier(
        n_estimators=n_estimators,
        max_depth=max_depth,
        n_jobs=-1,
        random_state=random_state,
    )

    pipe = Pipeline([("pre", preprocessor), ("clf", clf)])
    pipe.fit(X_train, y_train)

    # Eval
    y_pred = pipe.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"Accuracy: {acc:.4f}")

    # If classifier supports predict_proba (it does), compute ROC AUC
    try:
        y_prob = pipe.predict_proba(X_test)[:, 1]
        auc = roc_auc_score(y_test, y_prob)
        print(f"ROC AUC: {auc:.4f}")
    except Exception:
        print("ROC AUC unavailable (no predict_proba).")

    print("Classification report:\n", classification_report(y_test, y_pred, digits=4))

    # Save
    joblib.dump(pipe, out_path)
    print(f"Saved trained pipeline to {out_path}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="fake_users.csv", help="Input CSV path")
    ap.add_argument("--out", default="model_rf.pkl", help="Output model path")
    ap.add_argument("--n-estimators", type=int, default=300, help="Number of trees")
    ap.add_argument("--max-depth", type=int, default=None, help="Max depth for trees (None = unlimited)")
    ap.add_argument("--seed", type=int, default=0, help="Random seed")
    args = ap.parse_args()

    main(
        data_path=args.data,
        out_path=args.out,
        n_estimators=args.n_estimators,
        max_depth=args.max_depth,
        random_state=args.seed,
    )
