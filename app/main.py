from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import folium
import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit_folium import st_folium

from analytics import get_model_summary, load_claims, score_claims
from storage import VALID_REVIEW_STATUSES, get_all_reviews, upsert_review

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data' / 'processed'

st.set_page_config(
    page_title='AranyaIQ | Forest Rights Intelligence & WebGIS',
    page_icon='🌿',
    layout='wide',
    initial_sidebar_state='expanded',
)

st.markdown(
    '''<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
h1, h2, h3, h4 { font-family: 'Space Grotesk', sans-serif; }
.block-container { padding-top: 1.25rem; padding-bottom: 2rem; }
[data-testid="stSidebar"] { background: #0e1916; border-right: 1px solid #1f352d; }
.stApp { background: #0a1210; color: #e2ede7; }
.small-muted { color: #9bb1a6; font-size: 13px; letter-spacing: 0.04em; }
.stMetric {
    background: #111f1b;
    border: 1px solid #29443a;
    padding: 14px 16px;
    border-radius: 12px;
}
.legend-box {
    background: #111f1b;
    border: 1px solid #29443a;
    border-radius: 10px;
    padding: 10px 14px;
    font-size: 13px;
    margin-top: 8px;
}
</style>''',
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def get_scored_data() -> pd.DataFrame:
    return score_claims(load_claims())


claims = get_scored_data().copy()
reviews = get_all_reviews()
claims['review_status'] = claims['claim_id'].map(lambda cid: reviews.get(cid, {}).get('review_status', 'Unreviewed'))
claims['reviewer_notes'] = claims['claim_id'].map(lambda cid: reviews.get(cid, {}).get('reviewer_notes', ''))
claims['reviewer_name'] = claims['claim_id'].map(lambda cid: reviews.get(cid, {}).get('reviewer_name', ''))

# Sidebar
st.sidebar.markdown('## 🌿 AranyaIQ')
st.sidebar.caption('AI-Powered Forest Rights Intelligence • Odisha Pilot')
st.sidebar.markdown('---')

search_query = st.sidebar.text_input('Search Claim ID or District', placeholder='e.g. DEMO-012 or Koraput')
districts = ['All districts'] + sorted(claims.district.unique().tolist())
district = st.sidebar.selectbox('District', districts)
claim_types = sorted(claims.claim_type.unique().tolist())
selected_types = st.sidebar.multiselect('Claim Category', claim_types, default=claim_types)
status = st.sidebar.multiselect('Claim Status', ['Approved', 'Pending', 'Rejected'], default=['Approved', 'Pending', 'Rejected'])
priority = st.sidebar.multiselect('Risk Category', ['High', 'Medium', 'Low'], default=['High', 'Medium', 'Low'])
min_risk = st.sidebar.slider('Minimum Risk Index (0-100)', 0, 100, 0, 5)

st.sidebar.markdown('### Map Layers')
show_parcels = st.sidebar.toggle('Parcel Polygons', True)
show_forest = st.sidebar.toggle('Forest-Screening Zones', True)
show_centroids = st.sidebar.toggle('District Centroids', False)

st.sidebar.markdown('---')
st.sidebar.caption(
    '⚠️ Synthetic demonstration dataset (`SYNTHETIC_DEMO_NOT_GOVERNMENT_RECORD`). '
    'AI flags are review cues, never findings of fraud or legal violations.'
)

# Apply filters
filtered = claims.copy()
if search_query.strip():
    q = search_query.strip().lower()
    filtered = filtered[
        filtered.claim_id.str.lower().str.contains(q) | filtered.district.str.lower().str.contains(q)
    ]
if district != 'All districts':
    filtered = filtered[filtered.district == district]
filtered = filtered[
    filtered.claim_type.isin(selected_types)
    & filtered.status.isin(status)
    & filtered.review_priority.isin(priority)
    & (filtered.risk_index >= min_risk)
]

# Header
st.title('AranyaIQ — Forest Rights Intelligence')
st.markdown('**AI-assisted geospatial screening for transparent, evidence-led Forest Rights Act (FRA) claim review.**')
st.markdown('<p class="small-muted">ODISHA PILOT · WEBGIS · ISOLATION FOREST ANOMALY DETECTION · HUMAN-IN-THE-LOOP</p>', unsafe_allow_html=True)

# Top KPIs
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric('Claims in View', f'{len(filtered):,}')
k2.metric('Pending Claims', f'{(filtered.status == "Pending").sum():,}')
k3.metric('Approved Claims', f'{(filtered.status == "Approved").sum():,}')
k4.metric('High-Risk Flagged', f'{(filtered.review_priority == "High").sum():,}')
k5.metric('Avg Risk Index', f'{filtered.risk_index.mean():.1f}' if len(filtered) else '0.0')

tab_map, tab_analytics, tab_ml, tab_review = st.tabs(
    ['🗺️ WebGIS Explorer', '📊 Analytics Dashboard', '🤖 AI/ML Engine', '📝 Claim Review & Export']
)

with tab_map:
    if filtered.empty:
        st.info('No claims match the current filters. Adjust sidebar filters to view geospatial records.')
    else:
        left, right = st.columns([1.7, 1], gap='large')
        with left:
            m = folium.Map(location=[20.4, 84.5], zoom_start=7, tiles=None, control_scale=True)
            folium.TileLayer(
                'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
                attr='Tiles © Esri',
                name='Satellite Imagery (Esri)',
                overlay=False,
            ).add_to(m)
            folium.TileLayer('OpenStreetMap', name='Street Map (OSM)', overlay=False).add_to(m)
            folium.TileLayer('CartoDB positron', name='Light Basemap', overlay=False).add_to(m)

            if show_forest:
                forest = json.loads((DATA / 'demo_forest_zones.geojson').read_text())
                folium.GeoJson(
                    forest,
                    name='Forest-Screening Zones',
                    style_function=lambda x: {'color': '#50b887', 'fillColor': '#50b887', 'weight': 1.2, 'fillOpacity': 0.16},
                    tooltip=folium.GeoJsonTooltip(fields=['district', 'note']),
                ).add_to(m)

            if show_parcels:
                parcels = json.loads((DATA / 'demo_parcels.geojson').read_text())
                keep = set(filtered.claim_id)
                parcels['features'] = [f for f in parcels['features'] if f['properties']['claim_id'] in keep]
                folium.GeoJson(
                    parcels,
                    name='Claim Parcel Polygons',
                    style_function=lambda x: {'color': '#e8b45b', 'fillColor': '#e8b45b', 'weight': 1.2, 'fillOpacity': 0.14},
                    tooltip=folium.GeoJsonTooltip(fields=['claim_id', 'district']),
                ).add_to(m)

            if show_centroids:
                centroids = json.loads((DATA / 'odisha_district_centroids.geojson').read_text())
                folium.GeoJson(
                    centroids,
                    name='District Centroids',
                    marker=folium.CircleMarker(radius=5, color='#7dd3fc', fill=True, fill_opacity=0.8),
                    tooltip=folium.GeoJsonTooltip(fields=['district']),
                ).add_to(m)

            colors = {'High': '#ef6b63', 'Medium': '#e8b45b', 'Low': '#50b887'}
            for r in filtered.itertuples():
                folium.CircleMarker(
                    [r.latitude, r.longitude],
                    radius=5 if r.review_priority == 'Low' else 7,
                    color=colors[r.review_priority],
                    fill=True,
                    fill_opacity=0.85,
                    tooltip=f'{r.claim_id} · {r.district} · {r.review_priority} Risk ({r.risk_index})',
                    popup=(
                        f'<b>{r.claim_id}</b><br>'
                        f'District: {r.district}<br>'
                        f'Category: {r.claim_type}<br>'
                        f'Status: {r.status}<br>'
                        f'Risk: {r.review_priority} ({r.risk_index}/100)<br>'
                        f'Review: {r.review_status}<br>'
                        f'Flags: {r.rule_flags}'
                    ),
                ).add_to(m)

            folium.LayerControl(collapsed=False).add_to(m)
            st_folium(m, height=560, use_container_width=True, returned_objects=[])
            st.markdown(
                '<div class="legend-box">'
                '<b>Map Legend:</b> &nbsp; '
                '<span style="color:#ef6b63;">● High Risk</span> &nbsp;|&nbsp; '
                '<span style="color:#e8b45b;">● Medium Risk</span> &nbsp;|&nbsp; '
                '<span style="color:#50b887;">● Low Risk</span> &nbsp;|&nbsp; '
                '<span style="color:#50b887;">■ Forest-Screening Zone</span> &nbsp;|&nbsp; '
                '<span style="color:#e8b45b;">■ Parcel Polygon</span>'
                '</div>',
                unsafe_allow_html=True,
            )

        with right:
            st.subheader('Claim Detail Inspector')
            selected_id = st.selectbox('Select Claim to Inspect', filtered['claim_id'].tolist())
            row = filtered[filtered['claim_id'] == selected_id].iloc[0]
            st.markdown(f"**{row['claim_id']}** — {row['district']} ({row['claim_type']})")
            st.markdown(
                f"- **Claim Status:** `{row['status']}`\n"
                f"- **Risk Category:** `{row['review_priority']}` (Index: `{row['risk_index']}/100`, Score: `{row['anomaly_score']}`)\n"
                f"- **ML Anomaly Flag:** `{'Yes' if row['ml_flag'] else 'No'}`\n"
                f"- **Claimed Area:** `{row['claimed_area_ha']} ha` vs Parcel `{row['parcel_area_ha']} ha`\n"
                f"- **Overlap Ratio:** `{row['overlap_ratio']}` | **Forest Fraction:** `{row['forest_fraction']}`\n"
                f"- **Evidence Completeness:** `{row['evidence_completeness']}` | **Occupation Year:** `{int(row['claimed_occupation_year'])}`\n"
                f"- **Explainable Cues:** {row['rule_flags']}\n"
                f"- **Review Status:** `{row['review_status']}`"
            )
            if row['reviewer_notes']:
                st.info(f"**Saved Reviewer Notes ({row['reviewer_name']}):** {row['reviewer_notes']}")

with tab_analytics:
    if filtered.empty:
        st.info('No claims match the current filters.')
    else:
        c_a, c_b = st.columns(2)
        with c_a:
            st.subheader('Risk Category Distribution')
            counts = (
                filtered.review_priority.value_counts()
                .reindex(['High', 'Medium', 'Low'], fill_value=0)
                .rename_axis('Risk')
                .reset_index(name='Claims')
            )
            fig_pie = px.pie(
                counts,
                names='Risk',
                values='Claims',
                hole=0.62,
                color='Risk',
                color_discrete_map={'High': '#ef6b63', 'Medium': '#e8b45b', 'Low': '#50b887'},
            )
            fig_pie.update_layout(margin=dict(t=10, b=10, l=0, r=0), paper_bgcolor='rgba(0,0,0,0)', font_color='#dce8e1')
            st.plotly_chart(fig_pie, use_container_width=True)

        with c_b:
            st.subheader('Claim Category Breakdown')
            cat_df = filtered.groupby(['claim_type', 'review_priority']).size().reset_index(name='Claims')
            fig_cat = px.bar(
                cat_df,
                x='claim_type',
                y='Claims',
                color='review_priority',
                barmode='stack',
                color_discrete_map={'High': '#ef6b63', 'Medium': '#e8b45b', 'Low': '#50b887'},
            )
            fig_cat.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color='#dce8e1', margin=dict(t=10, b=10))
            st.plotly_chart(fig_cat, use_container_width=True)

        st.subheader('District-Wise Claim & High-Risk Distribution')
        dist = (
            filtered.groupby('district')
            .agg(claims=('claim_id', 'count'), high_risk=('review_priority', lambda s: (s == 'High').sum()))
            .reset_index()
            .sort_values('claims', ascending=False)
        )
        fig_dist = px.bar(
            dist,
            x='district',
            y=['claims', 'high_risk'],
            barmode='group',
            labels={'value': 'Records', 'district': 'District', 'variable': 'Measure'},
            color_discrete_sequence=['#4e9b79', '#ef6b63'],
        )
        fig_dist.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color='#dce8e1', xaxis_tickangle=-45, margin=dict(t=10, b=10))
        st.plotly_chart(fig_dist, use_container_width=True)

        st.subheader('Official Odisha FRA Context (Reference)')
        official = pd.DataFrame(
            [
                ['Claims received', 769977],
                ['Titles distributed / approved', 473936],
                ['Claims rejected', 146345],
                ['Claims disposed', 620281],
                ['Claims pending', 149696],
            ],
            columns=['Indicator', 'Count'],
        )
        st.dataframe(official, use_container_width=True, hide_index=True)
        st.caption('Source: Government of India, Lok Sabha Unstarred Question 4452 (Odisha status as of 28 Feb 2026). State totals only.')

with tab_ml:
    st.subheader('Isolation Forest Anomaly Detection & Explainability')
    summary = get_model_summary(claims)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric('Model', 'Isolation Forest')
    m2.metric('ML Anomalies', f"{summary['ml_anomalies']} ({summary['anomaly_rate_pct']}%)")
    m3.metric('Mean Anomaly Score', f"{summary['score_stats']['mean']}")
    m4.metric('Max Anomaly Score', f"{summary['score_stats']['max']}")

    col_left, col_right = st.columns(2)
    with col_left:
        st.markdown('**Anomaly Score Distribution**')
        fig_hist = px.histogram(
            filtered,
            x='anomaly_score',
            color='review_priority',
            nbins=30,
            color_discrete_map={'High': '#ef6b63', 'Medium': '#e8b45b', 'Low': '#50b887'},
        )
        fig_hist.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color='#dce8e1', margin=dict(t=10, b=10))
        st.plotly_chart(fig_hist, use_container_width=True)

    with col_right:
        st.markdown('**Feature Correlation with Anomaly Score**')
        corr_df = pd.DataFrame(
            [{'Feature': k, 'Correlation': v} for k, v in summary['feature_correlations'].items()]
        ).sort_values('Correlation', ascending=True)
        fig_corr = px.bar(corr_df, x='Correlation', y='Feature', orientation='h', color_discrete_sequence=['#50b887'])
        fig_corr.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color='#dce8e1', margin=dict(t=10, b=10))
        st.plotly_chart(fig_corr, use_container_width=True)

    st.info(
        'Important: Anomaly scores and rule-based cues highlight statistical or spatial irregularities for human review. '
        'They never constitute proof of fraud, ineligibility, or legal violation.',
        icon='ℹ️',
    )

with tab_review:
    st.subheader('Claim Review Queue & Persistence')
    if filtered.empty:
        st.info('No claims match the current filters.')
    else:
        csv_bytes = filtered.to_csv(index=False).encode('utf-8')
        st.download_button(
            label='⬇️ Export Filtered Claims to CSV',
            data=csv_bytes,
            file_name='aranyaiq_filtered_claims.csv',
            mime='text/csv',
        )

        cols = [
            'claim_id',
            'district',
            'claim_type',
            'status',
            'review_priority',
            'risk_index',
            'anomaly_score',
            'review_status',
            'reviewer_notes',
            'rule_flags',
        ]
        view = filtered.sort_values(['risk_index'], ascending=[False])[cols]
        st.dataframe(view, use_container_width=True, hide_index=True, height=340)

        st.markdown('---')
        st.subheader('Update Claim Review')
        with st.form('review_form'):
            target_id = st.selectbox('Claim ID', view['claim_id'].tolist())
            current_row = filtered[filtered['claim_id'] == target_id].iloc[0]
            new_status = st.selectbox(
                'Review Status',
                VALID_REVIEW_STATUSES,
                index=VALID_REVIEW_STATUSES.index(current_row['review_status'])
                if current_row['review_status'] in VALID_REVIEW_STATUSES
                else 0,
            )
            reviewer_name = st.text_input('Reviewer Name', value=current_row['reviewer_name'] or 'Forest Officer')
            notes = st.text_area('Reviewer Notes', value=current_row['reviewer_notes'] or '')
            submitted = st.form_submit_button('Save Review Decision')
            if submitted:
                upsert_review(target_id, new_status, notes, reviewer_name)
                st.success(f'Saved review for {target_id} ({new_status}).')
                st.rerun()
