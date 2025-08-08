import streamlit as st
import pandas as pd
import urllib.request
import json
from pandas import json_normalize
from urllib.parse import urlencode, quote_plus, unquote
import plotly.graph_objects as go
import re

# --- 24:00 처리 함수 ---
def fix_24hour_times(dt_series):
    def fix_time(s):
        if isinstance(s, str) and re.match(r"\d{4}-\d{2}-\d{2} 24:00", s):
            day = pd.to_datetime(s[:10])
            day = day + pd.Timedelta(days=1)
            return day.strftime('%Y-%m-%d') + " 00:00"
        return s
    return dt_series.apply(fix_time)

# --- 데이터 요청 함수 ---
@st.cache_data(show_spinner=False)
def get_air_quality_df(station='광교동', rows=300):
    api = 'http://apis.data.go.kr/B552584/ArpltnInforInqireSvc/getMsrstnAcctoRltmMesureDnsty'
    key = unquote('8imLOEIhmGIxq8Ud7TglAuHG2zQ%2BA2wGRiPnVhbHb60UJDhwJlbMqzv4SOTE5B9D3Moc713ob6bioiJywC3S3Q%3D%3D')
    queryParams = '?' + urlencode({
        quote_plus('serviceKey'): key,
        quote_plus('returnType'): 'json',
        quote_plus('numOfRows'): str(rows),
        quote_plus('pageNo'): '1',
        quote_plus('stationName'): station,
        quote_plus('dataTerm'): '3MONTH',
        quote_plus('ver'): '1.0'
    })
    url = api + queryParams
    text = urllib.request.urlopen(url).read().decode('utf-8')
    json_return = json.loads(text)
    get_data = json_return.get('response')
    df = json_normalize(get_data['body']['items'])
    return df

# --- Streamlit App UI ---
st.set_page_config("광교동 미세먼지 시각화", layout="wide", page_icon="🌫️")
st.title("🌫️ 광교동 미세먼지 실시간 시각화")
st.caption("공공데이터포털 환경부 OpenAPI 활용, 최근 3개월간 데이터 (출처: 에어코리아)")

# 데이터 불러오기
with st.spinner('데이터 불러오는 중...'):
    df = get_air_quality_df('광교동', 300)

# 컬럼 한글 라벨링
col_map = {
    'dataTime': '측정시각',
    'pm10Value': '미세먼지(PM10) ㎍/㎥',
    'pm25Value': '초미세먼지(PM2.5) ㎍/㎥',
    'o3Value': '오존(O3) ppm',
    'no2Value': '이산화질소(NO2) ppm',
    'coValue': '일산화탄소(CO) ppm',
    'so2Value': '아황산가스(SO2) ppm',
    'khaiValue': '통합대기환경지수',
}

df = df[[*col_map.keys()]].copy()
df.rename(columns=col_map, inplace=True)

# 24:00 처리
df['측정시각'] = fix_24hour_times(df['측정시각'])
df['측정시각'] = pd.to_datetime(df['측정시각'], format='%Y-%m-%d %H:%M')

# 숫자 변환
for c in col_map.values():
    if 'ppm' in c or '㎍/㎥' in c or '지수' in c:
        df[c] = pd.to_numeric(df[c], errors='coerce')

# 최신 데이터
latest = df.iloc[0]
st.subheader(f"가장 최근 측정 ({latest['측정시각']:%Y-%m-%d %H:%M})")
st.metric("통합대기환경지수 (KHAI)", latest['통합대기환경지수'])

# --- 색상 결정 함수 (환경부 기준) ---
def get_pm_color(value, pm_type="PM10"):
    if pm_type == "PM10":
        if value <= 30: return "green"
        elif value <= 80: return "yellow"
        elif value <= 150: return "orange"
        else: return "red"
    elif pm_type == "PM2.5":
        if value <= 15: return "green"
        elif value <= 35: return "yellow"
        elif value <= 75: return "orange"
        else: return "red"

# --- 게이지 그래프 함수 ---
def draw_gauge(value, max_val, label, pm_type):
    fig = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = value,
        gauge = {
            'axis': {'range': [0, max_val]},
            'bar': {'color': get_pm_color(value, pm_type)},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, max_val*0.25], 'color': "rgba(0,255,0,0.2)"},
                {'range': [max_val*0.25, max_val*0.55], 'color': "rgba(255,255,0,0.2)"},
                {'range': [max_val*0.55, max_val*0.85], 'color': "rgba(255,165,0,0.2)"},
                {'range': [max_val*0.85, max_val], 'color': "rgba(255,0,0,0.2)"}
            ]
        },
        title = {'text': label}
    ))
    fig.update_layout(height=300, margin=dict(t=50, b=0, l=0, r=0))
    return fig

# --- 출력 ---
col1, col2 = st.columns(2)
with col1:
    st.plotly_chart(draw_gauge(latest['미세먼지(PM10) ㎍/㎥'], 200, "미세먼지 (PM10)", "PM10"))
with col2:
    st.plotly_chart(draw_gauge(latest['초미세먼지(PM2.5) ㎍/㎥'], 100, "초미세먼지 (PM2.5)", "PM2.5"))

# 📋 데이터 테이블
with st.expander("전체 데이터 테이블 (최근순)"):
    st.dataframe(df.style.highlight_max(axis=0), height=400)

# 다운로드
csv = df.to_csv(index=False, encoding='utf-8-sig')
st.download_button("📥 데이터 CSV로 다운로드", csv, file_name="광교동_미세먼지.csv", mime="text/csv")

