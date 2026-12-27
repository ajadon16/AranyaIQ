from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import io
from typing import Optional

from app.analytics import load_claims, score_claims, get_model_summary
from app.storage import get_all_reviews, upsert_review, VALID_REVIEW_STATUSES

app = FastAPI(
    title='AranyaIQ API',
    description='AI-Powered Forest Rights Intelligence & Geospatial Decision Support API',
    version='1.0.0',
)


class ReviewUpdate(BaseModel):
    review_status: str
    reviewer_notes: str = ''
    reviewer_name: str = 'Officer'


@app.get('/health')
def health():
    return {'status': 'ok', 'service': 'AranyaIQ', 'version': '1.0.0'}


@app.get('/api/claims')
def list_claims(
    district: Optional[str] = None,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    search: Optional[str] = None,
):
    df = score_claims(load_claims())
    reviews = get_all_reviews()
    df['review_status'] = df['claim_id'].map(lambda cid: reviews.get(cid, {}).get('review_status', 'Unreviewed'))
    df['reviewer_notes'] = df['claim_id'].map(lambda cid: reviews.get(cid, {}).get('reviewer_notes', ''))

    if district and district != 'All districts':
        df = df[df['district'] == district]
    if status:
        df = df[df['status'] == status]
    if priority:
        df = df[df['review_priority'] == priority]
    if search:
        q = search.lower()
        df = df[df['claim_id'].str.lower().str.contains(q) | df['district'].str.lower().str.contains(q)]

    return {'count': len(df), 'claims': df.to_dict(orient='records')}


@app.post('/api/claims/{claim_id}/review')
def update_claim_review(claim_id: str, payload: ReviewUpdate):
    if payload.review_status not in VALID_REVIEW_STATUSES:
        raise HTTPException(status_code=400, detail=f'Invalid review_status. Must be one of {VALID_REVIEW_STATUSES}')
    saved = upsert_review(
        claim_id=claim_id,
        review_status=payload.review_status,
        reviewer_notes=payload.reviewer_notes,
        reviewer_name=payload.reviewer_name,
    )
    return {'status': 'saved', 'review': saved}


@app.get('/api/ml/summary')
def ml_summary():
    df = score_claims(load_claims())
    return get_model_summary(df)


@app.get('/api/export/csv')
def export_csv(district: Optional[str] = Query(default=None)):
    df = score_claims(load_claims())
    if district and district != 'All districts':
        df = df[df['district'] == district]
    buf = io.StringIO()
    df.to_csv(buf, index=False)
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type='text/csv',
        headers={'Content-Disposition': 'attachment; filename=aranyaiq_claims_export.csv'},
    )
