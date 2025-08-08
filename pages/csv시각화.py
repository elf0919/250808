import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="CSV 멀티 그래프 시각화", layout="wide")

st.title("📊 CSV 멀티 그래프 시각화 대시보드")

# CSV 업로드
uploaded_file = st.file_uploader("CSV 파일을 업로드하세요", type=["csv"])

if uploaded_file is not None:
    # CSV 읽기
    df = pd.read_csv(uploaded_file)

    st.subheader("데이터 미리보기")
    st.dataframe(df.head())

    # 시간 컬럼 탐색
    datetime_columns = [col for col in df.columns if 'time' in col.lower() or 'date' in col.lower()]
    if datetime_columns:
        time_col = st.selectbox("시간 컬럼 선택", datetime_columns)
    else:
        time_col = st.selectbox("시간 컬럼 선택", df.columns)

    # 시간 컬럼 변환
    df[time_col] = pd.to_datetime(df[time_col], errors='coerce')

    # 값 컬럼 선택
    value_col = st.selectbox("값 컬럼 선택", [col for col in df.columns if col != time_col])

    # 레이아웃 분할
    col1, col2 = st.columns(2)
    col3, col4 = st.columns(2)

    # 라인 차트
    with col1:
        st.subheader("📈 라인 차트")
        fig_line = px.line(df, x=time_col, y=value_col, title=f"{value_col} 시간 추이")
        st.plotly_chart(fig_line, use_container_width=True)

    # 바 차트
    with col2:
        st.subheader("📊 바 차트")
        fig_bar = px.bar(df, x=time_col, y=value_col, title=f"{value_col} 바 차트")
        st.plotly_chart(fig_bar, use_container_width=True)

    # 산점도
    with col3:
        st.subheader("🔵 산점도")
        fig_scatter = px.scatter(df, x=time_col, y=value_col, title=f"{value_col} 산점도")
        st.plotly_chart(fig_scatter, use_container_width=True)

    # 박스플롯
    with col4:
        st.subheader("📦 박스플롯")
        fig_box = px.box(df, x=time_col, y=value_col, title=f"{value_col} 박스플롯")
        st.plotly_chart(fig_box, use_container_width=True)

else:
    st.info("왼쪽에서 CSV 파일을 업로드하세요.")


