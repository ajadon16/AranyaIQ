"""Generate deterministic, explicitly synthetic FRA claim and geospatial demo data."""
from pathlib import Path
import json, math
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'data'/'processed'; OUT.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(42)
# Approximate district headquarters coordinates, Odisha. Points are for demonstration only.
districts={
'Angul':(20.84,85.10),'Balangir':(20.71,83.49),'Balasore':(21.49,86.93),'Bargarh':(21.33,83.62),'Bhadrak':(21.06,86.50),
'Boudh':(20.84,84.33),'Cuttack':(20.46,85.88),'Deogarh':(21.54,84.73),'Dhenkanal':(20.66,85.60),'Gajapati':(18.99,84.23),
'Ganjam':(19.38,84.93),'Jagatsinghpur':(20.26,86.17),'Jajpur':(20.85,86.33),'Jharsuguda':(21.86,84.01),'Kalahandi':(19.91,83.17),
'Kandhamal':(20.13,84.04),'Kendrapara':(20.50,86.42),'Keonjhar':(21.63,85.58),'Khordha':(20.18,85.62),'Koraput':(18.81,82.71),
'Malkangiri':(18.35,81.90),'Mayurbhanj':(21.93,86.73),'Nabarangpur':(19.23,82.55),'Nayagarh':(20.13,85.10),'Nuapada':(20.82,82.54),
'Puri':(19.81,85.83),'Rayagada':(19.17,83.42),'Sambalpur':(21.47,83.97),'Subarnapur':(20.84,83.92),'Sundargarh':(22.12,84.04)}
rows=[]; features=[]
for i in range(420):
    d=list(districts)[i%len(districts)]; lat0,lon0=districts[d]
    lat=lat0+rng.normal(0,.055); lon=lon0+rng.normal(0,.06)
    claimed=float(np.clip(rng.lognormal(1.1,.55),.15,18))
    surveyed=claimed*float(rng.normal(1,.16))
    forest=float(np.clip(rng.beta(2,3),0,1))
    evidence=float(np.clip(rng.beta(4,2),0,1))
    overlap=float(np.clip(rng.beta(1.2,8),0,1))
    tribal_share=float(np.clip(rng.normal(.34,.18),.02,.95))
    years=int(rng.integers(1990,2025))
    status=rng.choice(['Approved','Pending','Rejected'],p=[.60,.24,.16])
    # Inject deliberately anomalous records for model/rule demonstration.
    if i in (7,29,66,103,147,188,231,277,319,388):
        claimed*=3.8; overlap=float(rng.uniform(.55,.95)); evidence=float(rng.uniform(.05,.3))
    if i in (14,51,95,162,204,260,344): years=int(rng.integers(2006,2025))
    cid=f'FRA-DEMO-{i+1:04d}'
    rows.append({'claim_id':cid,'district':d,'claim_type':rng.choice(['Individual','Community'],p=[.84,.16]),'status':status,
      'claimed_area_ha':round(claimed,3),'parcel_area_ha':round(max(.1,surveyed),3),'forest_fraction':round(forest,3),
      'evidence_completeness':round(evidence,3),'overlap_ratio':round(overlap,3),'tribal_population_share':round(tribal_share,3),
      'claimed_occupation_year':years,'latitude':round(lat,6),'longitude':round(lon,6),
      'data_origin':'SYNTHETIC_DEMO_NOT_GOVERNMENT_RECORD'})
    # Parcel rectangles, approximate visualization only.
    dx=.004; dy=.003
    ring=[[lon-dx,lat-dy],[lon+dx,lat-dy],[lon+dx,lat+dy],[lon-dx,lat+dy],[lon-dx,lat-dy]]
    features.append({'type':'Feature','properties':{'claim_id':cid,'district':d,'geometry_note':'synthetic illustrative parcel'},'geometry':{'type':'Polygon','coordinates':[ring]}})
pd.DataFrame(rows).to_csv(OUT/'demo_claims.csv',index=False)
(OUT/'demo_parcels.geojson').write_text(json.dumps({'type':'FeatureCollection','name':'Synthetic illustrative parcels','features':features},indent=2))
# Demo forest alert polygons, explicitly not actual forest inventory.
forest_features=[]
for j,(d,(lat,lon)) in enumerate(districts.items()):
    if j%2==0:
        r=.045; coords=[]
        for k in range(25):
            a=2*math.pi*k/24; coords.append([lon+r*math.cos(a),lat+r*.72*math.sin(a)])
        forest_features.append({'type':'Feature','properties':{'district':d,'note':'synthetic forest-screening zone; replace with official FSI/Bhuvan layer'},'geometry':{'type':'Polygon','coordinates':[coords]}})
(OUT/'demo_forest_zones.geojson').write_text(json.dumps({'type':'FeatureCollection','name':'Synthetic forest screening zones','features':forest_features},indent=2))
# District anchor points for map and filtering.
(OUT/'odisha_district_centroids.geojson').write_text(json.dumps({'type':'FeatureCollection','features':[{'type':'Feature','properties':{'district':d,'note':'approximate district-headquarters coordinate'},'geometry':{'type':'Point','coordinates':[xy[1],xy[0]]}} for d,xy in districts.items()]},indent=2))
print(f'Generated {len(rows)} synthetic claim records across {len(districts)} Odisha districts')
