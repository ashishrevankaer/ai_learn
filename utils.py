# utils.py
"""
Compatibility utilities for the project.

Provides:
 - build_features(ans) -> DataFrame   (used by app.py)
 - predict(features_df) -> (recs, strengths)  (used by app.py)
 - build_features_from_answer_dict(ans) -> DataFrame (alternative)
 - predict_top3_and_strengths(features_df) -> dict (alternative)
"""

import os
import pandas as pd
import joblib
import xgboost as xgb
import numpy as np

MODEL_PATH = os.path.join("saved_models","xgb_model.json")
SCALER_PATH = os.path.join("saved_models","preprocess.pkl")
LE_PATH = os.path.join("saved_models","label_encoder.pkl")

Q_COLS = [f"Q{i}" for i in range(1,16)]

def _normalize_answers(ans: dict):
    normalized = {}
    for i in range(1,16):
        kU = f"Q{i}"
        kL = f"q{i}"
        if kU in ans:
            val = ans.get(kU)
        elif kL in ans:
            val = ans.get(kL)
        else:
            val = 0
        try:
            normalized[kU] = float(val)
        except:
            normalized[kU] = 0.0
    return normalized

def build_features(ans: dict):
    return build_features_from_answer_dict(ans)

def build_features_from_answer_dict(ans: dict):
    normalized = _normalize_answers(ans)

    prog = ['Q1','Q4','Q7','Q10','Q13']
    math = ['Q2','Q5','Q8','Q11']
    logic = ['Q3','Q6','Q9','Q12','Q14','Q15']

    programming_score = sum(normalized[q] for q in prog)
    math_score = sum(normalized[q] for q in math)
    logic_score = sum(normalized[q] for q in logic)

    years = ans.get('Years_Experience', ans.get('Years_experience', ans.get('Years experience', 0)))
    try:
        years = float(years)
    except:
        years = 0.0

    interests = ans.get('Primary_Interest', ans.get('primary_interest', ans.get('interests', [])))
    if isinstance(interests, str):
        interests = [s.strip() for s in interests.split(',') if s.strip()]
    num_interests = len(interests) if isinstance(interests, (list,tuple)) else 0

    df = pd.DataFrame([{
        "programming_score": programming_score,
        "math_score": math_score,
        "logic_score": logic_score,
        "Years_Experience": years,
        "num_interests": num_interests
    }])

    return df

def predict(features_df):
    out = predict_top3_and_strengths(features_df)
    recs = out.get('top3', [])
    strengths = out.get('strengths', {})
    return recs, strengths

def predict_top3_and_strengths(features_df):
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Trained model not found at {MODEL_PATH}. Run train_model.py first.")
    if not os.path.exists(SCALER_PATH):
        raise FileNotFoundError(f"Preprocessor not found at {SCALER_PATH}. Run train_model.py first.")
    if not os.path.exists(LE_PATH):
        raise FileNotFoundError(f"Label encoder not found at {LE_PATH}. Run train_model.py first.")

    scaler = joblib.load(SCALER_PATH)
    le = joblib.load(LE_PATH)

    Xs = scaler.transform(features_df.values)
    d = xgb.DMatrix(Xs)

    bst = xgb.Booster()
    bst.load_model(MODEL_PATH)
    probs = bst.predict(d)[0]

    probs = np.array(probs, dtype=float)
    if probs.sum() == 0:
        probs_pct = probs
    else:
        probs_pct = (probs / probs.sum()) * 100.0

    top_idx = probs.argsort()[-3:][::-1]
    top3 = []
    for idx in top_idx:
        try:
            label = le.inverse_transform([int(idx)])[0]
        except Exception:
            label = str(int(idx))
        top3.append((label, float(round(probs_pct[int(idx)], 2))))

    strengths = {
        "Programming": int(min(100, round(features_df['programming_score'].iloc[0] / (5*5) * 100))),
        "Math & Stats": int(min(100, round(features_df['math_score'].iloc[0] / (4*5) * 100))),
        "Logic": int(min(100, round(features_df['logic_score'].iloc[0] / (6*5) * 100)))
    }

    return {"top3": top3, "strengths": strengths, "raw_probs": probs_pct.tolist()}
