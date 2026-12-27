from app.analytics import load_claims, score_claims, get_model_summary
from app.storage import upsert_review, get_all_reviews


def test_demo_data_is_present_and_synthetic():
    df = load_claims()
    assert len(df) >= 300
    assert set(df.data_origin) == {'SYNTHETIC_DEMO_NOT_GOVERNMENT_RECORD'}
    assert df.district.nunique() == 30


def test_scoring_adds_review_fields():
    scored = score_claims(load_claims())
    for c in ['anomaly_score', 'risk_index', 'ml_flag', 'rule_flags', 'review_priority']:
        assert c in scored.columns
    assert set(scored.review_priority) <= {'High', 'Medium', 'Low'}


def test_rule_flags_are_explainable():
    scored = score_claims(load_claims())
    assert scored.rule_flags.notna().all()


def test_model_summary_structure():
    scored = score_claims(load_claims())
    summary = get_model_summary(scored)
    assert summary['total_records'] == len(scored)
    assert 'risk_distribution' in summary
    assert 'feature_correlations' in summary


def test_review_persistence(tmp_path):
    db = tmp_path / 'test_reviews.db'
    saved = upsert_review('DEMO-001', 'Under Review', 'Checking parcel boundary', 'Tester', db_path=db)
    assert saved['review_status'] == 'Under Review'
    reviews = get_all_reviews(db_path=db)
    assert 'DEMO-001' in reviews
    assert reviews['DEMO-001']['reviewer_notes'] == 'Checking parcel boundary'

