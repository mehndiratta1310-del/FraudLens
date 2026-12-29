import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import shap
from xgboost import XGBClassifier

ROOT_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = ROOT_DIR / "models"
DATA_DIR = ROOT_DIR / "data"

TX_TYPES = ["CASH_IN", "CASH_OUT", "DEBIT", "PAYMENT", "TRANSFER"]
REQUIRED_COLUMNS = ["step", "type", "amount", "nameDest"]

XGB_WEIGHT = 0.8
ISO_WEIGHT = 0.2

_CACHE = {}


def _load_artifacts():
    if _CACHE:
        return _CACHE

    xgb_model = XGBClassifier()
    xgb_model.load_model(MODELS_DIR / "xgb_model.json")

    iso_model = joblib.load(MODELS_DIR / "iso_model.pkl")

    with open(MODELS_DIR / "iso_bounds.json", "r", encoding="utf-8") as f:
        iso_bounds = json.load(f)

    with open(MODELS_DIR / "feature_cols.json", "r", encoding="utf-8") as f:
        feature_cols = json.load(f)

    explainer = shap.TreeExplainer(xgb_model)

    _CACHE.update(
        {
            "xgb": xgb_model,
            "iso": iso_model,
            "p1": float(iso_bounds["p1"]),
            "p99": float(iso_bounds["p99"]),
            "feature_cols": feature_cols,
            "explainer": explainer,
        }
    )
    return _CACHE


def build_features(df: pd.DataFrame, feature_cols: list[str]) -> pd.DataFrame:
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required CSV columns: {', '.join(missing)}")

    amounts = pd.to_numeric(df["amount"], errors="coerce").fillna(0.0).clip(lower=0.0)
    steps = pd.to_numeric(df["step"], errors="coerce").fillna(0).astype(int)
    tx_types = df["type"].astype(str).str.strip().str.upper()
    dests = df["nameDest"].astype(str).str.strip()

    out = pd.DataFrame(index=df.index)
    out["amount"] = amounts.astype(float)
    out["log_amount"] = np.log1p(amounts.astype(float))
    out["hour"] = (steps % 24).astype(int)
    out["is_merchant_dest"] = dests.str.startswith("M").astype(int)
    for tx_type in TX_TYPES:
        out[f"type_{tx_type}"] = (tx_types == tx_type).astype(int)

    return out[feature_cols]


def _risk_tier(score: float) -> str:
    if score >= 70.0:
        return "HIGH"
    if score >= 35.0:
        return "MEDIUM"
    return "LOW"


def _describe_feature(feature: str, row: pd.Series, impact: float) -> str:
    direction = "increased risk" if impact > 0 else "lowered risk"
    if feature == "amount":
        return f"Amount {row['amount']:,.2f} {direction}"
    if feature == "log_amount":
        return f"Scaled amount magnitude {direction}"
    if feature == "hour":
        return f"Transaction hour ({int(row['hour']):02d}:00) {direction}"
    if feature == "is_merchant_dest":
        kind = "Merchant recipient" if int(row["is_merchant_dest"]) == 1 else "Customer recipient"
        return f"{kind} {direction}"
    if feature.startswith("type_"):
        tx_name = feature.replace("type_", "")
        active = "is" if int(row[feature]) == 1 else "is not"
        return f"Type {active} {tx_name}, which {direction}"
    return f"{feature} {direction}"


def score_dataframe(df: pd.DataFrame, top_k_reasons: int = 3) -> list[dict]:
    if df.empty:
        return []

    art = _load_artifacts()
    X = build_features(df, art["feature_cols"])

    xgb_probs = art["xgb"].predict_proba(X)[:, 1]
    raw_iso = -art["iso"].decision_function(X)
    denom = max(art["p99"] - art["p1"], 1e-9)
    iso_scores = np.clip((raw_iso - art["p1"]) / denom, 0.0, 1.0)

    blended = XGB_WEIGHT * xgb_probs + ISO_WEIGHT * iso_scores
    risk_scores = np.round(blended * 100.0, 1)

    shap_vals = art["explainer"].shap_values(X)
    if isinstance(shap_vals, list):
        shap_vals = shap_vals[-1]

    results = []
    for pos, (_, raw_row) in enumerate(df.iterrows()):
        feat_row = X.iloc[pos]
        row_shap = shap_vals[pos]

        ranked_idx = np.argsort(np.abs(row_shap))[::-1][:top_k_reasons]
        top_reasons = []
        for idx in ranked_idx:
            feat_name = art["feature_cols"][idx]
            impact = float(round(float(row_shap[idx]), 4))
            top_reasons.append(
                {
                    "feature": feat_name,
                    "impact": impact,
                    "direction": "up" if impact > 0 else "down",
                    "reason": _describe_feature(feat_name, feat_row, impact),
                }
            )

        score = float(risk_scores[pos])
        results.append(
            {
                "step": int(pd.to_numeric(raw_row.get("step", 0), errors="coerce") or 0),
                "hour": int(feat_row["hour"]),
                "type": str(raw_row.get("type", "")).strip().upper(),
                "amount": float(feat_row["amount"]),
                "nameOrig": str(raw_row.get("nameOrig", "")),
                "nameDest": str(raw_row.get("nameDest", "")),
                "xgb_prob": round(float(xgb_probs[pos]), 4),
                "iso_score": round(float(iso_scores[pos]), 4),
                "risk_score": score,
                "risk_tier": _risk_tier(score),
                "top_reasons": top_reasons,
            }
        )

    return results


def score_transaction(tx: dict, top_k_reasons: int = 3) -> dict:
    return score_dataframe(pd.DataFrame([tx]), top_k_reasons=top_k_reasons)[0]


def score_csv(csv_path: str | Path, top_k_reasons: int = 3) -> list[dict]:
    return score_dataframe(pd.read_csv(csv_path), top_k_reasons=top_k_reasons)


if __name__ == "__main__":
    sample = pd.read_csv(DATA_DIR / "demo_upload.csv").head(10)
    scored = score_dataframe(sample)
    scored.sort(key=lambda r: r["risk_score"], reverse=True)
    for row in scored[:3]:
        print(json.dumps(row, indent=2))
