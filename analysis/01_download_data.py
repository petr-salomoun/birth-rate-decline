"""
Download data via World Bank REST API - fixed version.
"""
import urllib.request
import json
import pandas as pd
import os
import time

OUTPUT_DIR = "/home/salomounp/private/AI/science/birthrate/data"

indicators = {
    'SP.DYN.TFRT.IN': 'fertility_rate',
    'SP.URB.TOTL.IN.ZS': 'urban_pct',
    'SE.TER.ENRR.FE': 'female_tertiary',
    'IT.NET.USER.ZS': 'internet_pct',
    'IT.CEL.SETS.P2': 'mobile_per100',
    'SL.TLF.CACT.FE.ZS': 'female_labor',
    'SL.UEM.1524.ZS': 'youth_unemp',
    'NY.GDP.PCAP.PP.CD': 'gdp_pc_ppp',
    'SP.DYN.LE00.FE.IN': 'female_life_exp',
}

def fetch_wb(indicator, per_page=20000):
    url = f"https://api.worldbank.org/v2/country/all/indicator/{indicator}?date=1990:2022&format=json&per_page={per_page}"
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode())
    if len(data) < 2 or data[1] is None:
        return pd.DataFrame()
    records = []
    for r in data[1]:
        records.append({
            'country_code': r['countryiso3code'],
            'country_name': r['country']['value'],
            'year': int(r['date']),
            'value': r['value']
        })
    return pd.DataFrame(records)

all_data = {}
for code, name in indicators.items():
    try:
        df = fetch_wb(code)
        # drop rows with empty country code (aggregates)
        df = df[df['country_code'].str.len() == 3]
        df = df.rename(columns={'value': name})
        all_data[name] = df[['country_code','country_name','year',name]]
        print(f"  {name}: {len(df)} rows")
        time.sleep(0.3)
    except Exception as e:
        print(f"  FAIL {name}: {e}")

# Merge
print("Merging...")
merged = None
for name, df in all_data.items():
    if merged is None:
        merged = df
    else:
        merged = merged.merge(df[['country_code','year',name]], on=['country_code','year'], how='outer')

merged.to_csv(os.path.join(OUTPUT_DIR, 'wb_panel.csv'), index=False)
print(f"Done: {merged.shape}")
print(merged[['fertility_rate','urban_pct','internet_pct','female_labor']].describe())
