from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

FEATURES = [
    'claimed_area_ha',
    'parcel_area_ha',
    'forest_fraction',
    'evidence_completeness',
    'overlap_ratio',
    'tribal_population_share',
    'claimed_occupation_year',
]


def load_claims(path=None):
    path = Path(path) if path else Path(__file__).resolve().parents[1] / 'data/processed/demo_claims.csv'
    return pd.read_csv(path)


def score_claims(df: pd.DataFrame, contamination: float = 0.08) -> pd.DataFrame:
    out = df.copy()
    x = out[FEATURES].astype(float)
    scaler = StandardScaler()
    x_scaled = scaler.fit_transform(x)

    model = IsolationForest(n_estimators=250, contamination=contamination, random_state=42)
    model.fit(x_scaled)

    raw_scores = -model.decision_function(x_scaled)
    out['anomaly_score'] = raw_scores.round(4)
    # Normalized 0-100 risk index for intuitive UI display
    min_s, max_s = raw_scores.min(), raw_scores.max()
    if max_s > min_s:
        out['risk_index'] = (((raw_scores - min_s) / (max_s - min_s)) * 100).round(1)
    else:
        out['risk_index'] = 0.0

    out['ml_flag'] = model.predict(x_scaled) == -1

    checks = []
    for r in out.itertuples():
        reasons = []
        if r.overlap_ratio >= 0.5:
            reasons.append('High parcel overlap')
        if r.evidence_completeness < 0.35:
            reasons.append('Low evidence completeness')
        if r.claimed_occupation_year > 2005:
            reasons.append('Occupation year after FRA cut-off (verify evidence)')
        if r.claimed_area_ha > max(r.parcel_area_ha * 1.5, r.parcel_area_ha + 2):
            reasons.append('Claim area materially exceeds parcel area')
        if r.forest_fraction < 0.05:
            reasons.append('Low forest-screening intersection')
        checks.append('; '.join(reasons) if reasons else 'No rule-based issue detected')

    out['rule_flags'] = checks

    def _priority(r):
        has_rule = r.rule_flags != 'No rule-based issue detected'
        if r.ml_flag and has_rule:
            return 'High'
        if r.ml_flag or has_rule:
            return 'Medium'
        return 'Low'

    out['review_priority'] = out.apply(_priority, axis=1)
    return out


def get_model_summary(scored_df: pd.DataFrame) -> dict:
    """Return analytical and evaluation summary of the Isolation Forest model."""
    total = len(scored_df)
    flagged = int(scored_df['ml_flag'].sum())
    high_risk = int((scored_df['review_priority'] == 'High').sum())
    med_risk = int((scored_df['review_priority'] == 'Medium').sum())
    low_risk = int((scored_df['review_priority'] == 'Low').sum())

    # Feature correlations with anomaly_score for explainability
    corrs = {}
    for feat in FEATURES:
        c = scored_df[feat].astype(float).corr(scored_df['anomaly_score'])
        corrs[feat] = round(float(c) if not np.isnan(c) else 0.0, 3)

    return {
        'model': 'IsolationForest (n_estimators=250, StandardScaler)',
        'total_records': total,
        'ml_anomalies': flagged,
        'anomaly_rate_pct': round((flagged / total) * 100, 2) if total else 0.0,
        'risk_distribution': {'High': high_risk, 'Medium': med_risk, 'Low': low_risk},
        'score_stats': {
            'mean': round(float(scored_df['anomaly_score'].mean()), 4),
            'std': round(float(scored_df['anomaly_score'].std()), 4),
            'min': round(float(scored_df['anomaly_score'].min()), 4),
            'max': round(float(scored_df['anomaly_score'].max()), 4),
        },
        'feature_correlations': corrs,
    }

