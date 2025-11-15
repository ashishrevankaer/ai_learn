# train_model.py
"""
Train XGBoost model using CSV with header:
StudentID,Name,Primary_Interest, Years_Experience,
Q1,Q2,...,Q15,Recommended_Domain

Saves:
 - saved_models/xgb_model.json
 - saved_models/preprocess.pkl
 - saved_models/label_encoder.pkl
"""

import os
import joblib
import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split

CSV_PATH = os.path.join("data", "improved_student_data.csv")  # adjust if needed
SAVE_DIR = "saved_models"
os.makedirs(SAVE_DIR, exist_ok=True)

# Helper: expected Q columns in your CSV (case-sensitive)
Q_COLS = [f"Q{i}" for i in range(1, 16)]
LABEL_COL = "Recommended_Domain"

def load_and_validate(path):
    df = pd.read_csv(path)
    missing = [c for c in Q_COLS + [LABEL_COL] if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns in CSV: {missing}")
    return df

def feature_engineer(df):
    # convert Q columns to numeric (coerce errors to 0)
    for q in Q_COLS:
        df[q] = pd.to_numeric(df[q], errors='coerce').fillna(0).astype(float)

    # Define score groups (you can adjust the grouping logic later)
    prog = ['Q1','Q4','Q7','Q10','Q13']      # programming-related sample grouping
    math = ['Q2','Q5','Q8','Q11']           # math-related group
    logic = ['Q3','Q6','Q9','Q12','Q14','Q15']  # logic-related group

    df['programming_score'] = df[prog].sum(axis=1)
    df['math_score'] = df[math].sum(axis=1)
    df['logic_score'] = df[logic].sum(axis=1)

    # Optional: years of experience (if present) convert numeric
    if 'Years_Experience' in df.columns:
        df['Years_Experience'] = pd.to_numeric(df['Years_Experience'], errors='coerce').fillna(0.0)
    else:
        df['Years_Experience'] = 0.0

    # Primary_Interest: keep as count of comma-separated interests (if present)
    if 'Primary_Interest' in df.columns:
        df['num_interests'] = df['Primary_Interest'].fillna("").apply(lambda s: len(str(s).split(',')) if s else 0)
    else:
        df['num_interests'] = 0

    # Final feature set
    feature_cols = ['programming_score','math_score','logic_score','Years_Experience','num_interests']
    return df, feature_cols

def train():
    print("Loading CSV:", CSV_PATH)
    df = load_and_validate(CSV_PATH)
    df, feature_cols = feature_engineer(df)

    X = df[feature_cols].values
    y_raw = df[LABEL_COL].astype(str).values  # textual labels

    # label encode
    le = LabelEncoder()
    y = le.fit_transform(y_raw)

    # scale features
    scaler = StandardScaler()
    Xs = scaler.fit_transform(X)

    # train / test split
    X_train, X_test, y_train, y_test = train_test_split(Xs, y, test_size=0.2, random_state=42, stratify=y)

    dtrain = xgb.DMatrix(X_train, label=y_train)
    dtest = xgb.DMatrix(X_test, label=y_test)

    params = {
        'objective': 'multi:softprob',
        'num_class': len(le.classes_),
        'eta': 0.1,
        'max_depth': 6,
        'eval_metric': 'mlogloss',
    }

    print("Training XGBoost model...")
    bst = xgb.train(params, dtrain, num_boost_round=200, evals=[(dtest,'eval')], early_stopping_rounds=20, verbose_eval=True)

    # save artifacts
    model_path = os.path.join(SAVE_DIR, "xgb_model.json")
    scaler_path = os.path.join(SAVE_DIR, "preprocess.pkl")
    le_path = os.path.join(SAVE_DIR, "label_encoder.pkl")

    bst.save_model(model_path)
    joblib.dump(scaler, scaler_path)
    joblib.dump(le, le_path)

    # evaluation metrics
    preds = bst.predict(dtest)
    y_pred_top1 = np.argmax(preds, axis=1)
    acc = (y_pred_top1 == y_test).mean()
    # top-3 accuracy
    top3_ok = sum([1 if y_test[i] in preds[i].argsort()[-3:] else 0 for i in range(len(y_test))]) / len(y_test)

    print(f"Model saved to: {model_path}")
    print(f"Scaler saved to: {scaler_path}")
    print(f"LabelEncoder saved to: {le_path}")
    print(f"Test Accuracy (Top-1): {acc:.4f}")
    print(f"Test Accuracy (Top-3): {top3_ok:.4f}")
    print("Training complete.")
# train_model.py
import os
import joblib
import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split

CSV_PATH = os.path.join("data", "improved_student_data.csv")
SAVE_DIR = "saved_models"
os.makedirs(SAVE_DIR, exist_ok=True)

Q_COLS = [f"Q{i}" for i in range(1, 16)]
LABEL_COL = "Recommended_Domain"

def load_and_validate(path):
    df = pd.read_csv(path)
    missing = [c for c in Q_COLS + [LABEL_COL] if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns in CSV: {missing}")
    return df

def feature_engineer(df):
    for q in Q_COLS:
        df[q] = pd.to_numeric(df[q], errors='coerce').fillna(0).astype(float)

    prog = ['Q1','Q4','Q7','Q10','Q13']
    math = ['Q2','Q5','Q8','Q11']
    logic = ['Q3','Q6','Q9','Q12','Q14','Q15']

    df['programming_score'] = df[prog].sum(axis=1)
    df['math_score'] = df[math].sum(axis=1)
    df['logic_score'] = df[logic].sum(axis=1)

    if 'Years_Experience' in df.columns:
        df['Years_Experience'] = pd.to_numeric(df['Years_Experience'], errors='coerce').fillna(0.0)
    else:
        df['Years_Experience'] = 0.0

    if 'Primary_Interest' in df.columns:
        df['num_interests'] = df['Primary_Interest'].fillna("").apply(lambda s: len(str(s).split(',')) if s else 0)
    else:
        df['num_interests'] = 0

    feature_cols = ['programming_score','math_score','logic_score','Years_Experience','num_interests']
    return df, feature_cols

def train():
    print("Loading CSV:", CSV_PATH)
    df = load_and_validate(CSV_PATH)
    df, feature_cols = feature_engineer(df)

    X = df[feature_cols].values
    y_raw = df[LABEL_COL].astype(str).values

    le = LabelEncoder()
    y = le.fit_transform(y_raw)

    scaler = StandardScaler()
    Xs = scaler.fit_transform(X)

    X_train, X_test, y_train, y_test = train_test_split(Xs, y, test_size=0.2, random_state=42, stratify=y)

    dtrain = xgb.DMatrix(X_train, label=y_train)
    dtest = xgb.DMatrix(X_test, label=y_test)

    params = {
        'objective': 'multi:softprob',
        'num_class': len(le.classes_),
        'eta': 0.1,
        'max_depth': 6,
        'eval_metric': 'mlogloss',
    }

    print("Training XGBoost model...")
    bst = xgb.train(params, dtrain, num_boost_round=200, evals=[(dtest,'eval')], early_stopping_rounds=20, verbose_eval=True)

    model_path = os.path.join(SAVE_DIR, "xgb_model.json")
    scaler_path = os.path.join(SAVE_DIR, "preprocess.pkl")
    le_path = os.path.join(SAVE_DIR, "label_encoder.pkl")

    bst.save_model(model_path)
    joblib.dump(scaler, scaler_path)
    joblib.dump(le, le_path)

    preds = bst.predict(dtest)
    y_pred_top1 = np.argmax(preds, axis=1)
    acc = (y_pred_top1 == y_test).mean()
    top3_ok = sum([1 if y_test[i] in preds[i].argsort()[-3:] else 0 for i in range(len(y_test))]) / len(y_test)

    print(f"Model saved to: {model_path}")
    print(f"Scaler saved to: {scaler_path}")
    print(f"LabelEncoder saved to: {le_path}")
    print(f"Test Accuracy (Top-1): {acc:.4f}")
    print(f"Test Accuracy (Top-3): {top3_ok:.4f}")
    print("Training complete.")

if __name__ == "__main__":
    train()

if __name__ == "__main__":
    train()
