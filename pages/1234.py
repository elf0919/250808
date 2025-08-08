# strealit main화면

import streamlit as st

st.title("신나리자의 streamlit 연습장 ❤✌️")
st.write("힘들어요~~~")
st.write("2일차도 힘들어요~~~2222!!!!!!!")
st.success("오늘은 다양한 프로젝트 진행하신다고 하네요")

st.divider()
st.title("2행 2열 예제")

내용 = ""

col1, col2 =st.columns(2)
if col1.button("사랑") : 내용 ="사랑합니다."
if col2.button("겸손") : 내용 ="존경합니다."

col3, col4 =st.columns(2)
if col1.button("실존") : 내용 ="당신은 누구?."
if col2.button("협력") : 내용 ="도와주세요!!!!!"


st.markdown(f"### {내용}")
# 연습 3 : 이미지 2행 출력
열1, 열2 = st.columns(2)
with 열1 :
    st.image("https://i.namu.wiki/i/vPTM0_1lIRJbMIuQYDxFBs_rAKwZUi0z97j_sInLUiS99KJpWcopsb_k_2YpEvWKCNPc0-0O1cql3ci5x0JZFg.webp", width = 50)
    st.caption("삼일고 로고 ")
with 열2 :
    st.image("https://upload.wikimedia.org/wikipedia/commons/f/f3/Sangam_High_School.jpg", width = 500)
    st.caption("삼일고 전경 ")

