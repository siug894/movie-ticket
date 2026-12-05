import streamlit as st
import pandas as pd

# 페이지 너비를 넓게 설정하여 2열 레이아웃 구성
st.set_page_config(page_title="영화티켓 요금 안내 및 계산기", layout="wide")

# 상단 안내 문구 중앙 정렬
st.markdown(
    "<h4 style='text-align: center; color: #4B4B4B; margin-bottom: 30px; font-weight: normal;'>"
    "상영관, 시간, 인원에 따른 영화 요금을 확인하고 할인 혜택을 계산해 보세요!"
    "</h4>",
    unsafe_allow_html=True
)

# 좌측(안내 및 요금표)과 우측(실시간 계산기) 컬럼 분할
col_left, col_right = st.columns([1, 1], gap="large")

# ----------------- 좌측: 요금표 및 할인 혜택 안내 -----------------
with col_left:
    st.markdown("### 📑 영화티켓 요금표")
    
    # 요금표 데이터프레임 구성
    price_table = pd.DataFrame({
        "구분": [
            "조조 (10:00 이전)",
            "일반 (10:00 이후) - 평일(월~목)",
            "일반 (10:00 이후) - 주말(금~일)",
            "일반 (10:00 이후)"
        ],
        "청소년 (~19세)": ["8,000원", "13,000원", "15,000원", "-"],
        "어른 (20세~)": ["10,000원", "15,000원", "17,000원", "-"],
        "특별관 3D": ["-", "-", "-", "35,000원"]
    })
    
    # 인덱스 숨기고 표 형태로 표시
    st.dataframe(price_table, use_container_width=True, hide_index=True)
    
    st.write("")
    st.divider()
    
    st.markdown("### 📌 할인 혜택 안내")
    
    st.info(
        """
        - **인원 할인**: 총 인원수(청소년, 어른) **4인 이상 시 총금액의 15% 할인**
        - **제휴카드 결제**: **총금액의 20% 할인**
        - ⚠️ **주의사항**: 할인 혜택은 **중복 적용이 불가**합니다 (더 큰 할인 혜택이 자동 적용됩니다).
        """
    )

# ----------------- 우측: 실시간 요금 계산기 -----------------
with col_right:
    st.markdown("### 🧮 실시간 요금 계산기")
    
    # 1. 상영관 선택 (가로 배치)
    theater_type = st.radio(
        "상영관 선택",
        options=["2D 상영관", "특별관 3D"],
        horizontal=True
    )
    
    # 2. 시간대 선택 (2D 상영관일 때만 활성화)
    if theater_type == "2D 상영관":
        time_slot = st.radio(
            "시간대 선택",
            options=["조조 (10:00 이전)", "일반 (10:00 이후) - 평일(월~목)", "일반 (10:00 이후) - 주말(금~일)"],
            horizontal=True
        )
    else:
        time_slot = "일반 (10:00 이후)"
        st.write("")
    
    # 3. 청소년 및 어른 인원 입력
    c1, c2 = st.columns(2)
    with c1:
        teen_count = st.number_input("청소년 (~19세) 인원", min_value=0, value=0, step=1)
    with c2:
        adult_count = st.number_input("어른 (20세~) 인원", min_value=0, value=0, step=1)
        
    total_people = teen_count + adult_count
    
    # 4. 적용할 할인 선택 드롭다운
    discount_option = st.selectbox(
        "적용할 할인 선택",
        options=[
            "자동 적용 (가장 유리한 할인)",
            "제휴카드 결제 (20% 할인)",
            "4인 이상 단체 할인 (15% 할인)",
            "할인 미적용"
        ]
    )
    
    st.divider()
    
    # 단가 계산 로직
    if theater_type == "특별관 3D":
        unit_price_teen = 35000
        unit_price_adult = 35000
    else:
        if "조조" in time_slot:
            unit_price_teen = 8000
            unit_price_adult = 10000
        elif "평일" in time_slot:
            unit_price_teen = 13000
            unit_price_adult = 15000
        else:  # 주말
            unit_price_teen = 15000
            unit_price_adult = 17000

    base_total = (teen_count * unit_price_teen) + (adult_count * unit_price_adult)
    
    # 할인율 결정
    discount_rate = 0.0
    if discount_option == "자동 적용 (가장 유리한 할인)":
        # 제휴카드 20% 우선, 불가 시 4인 이상이면 15% 적용
        if total_people >= 4:
            discount_rate = 0.20  # 제휴카드 20%가 더 유리하다고 가정
        else:
            discount_rate = 0.0
    elif discount_option == "제휴카드 결제 (20% 할인)":
        discount_rate = 0.20
    elif discount_option == "4인 이상 단체 할인 (15% 할인)":
        if total_people >= 4:
            discount_rate = 0.15
        else:
            st.warning("⚠️ 4인 이상이어야 단체 할인이 적용됩니다.")
            discount_rate = 0.0
    else:
        discount_rate = 0.0

    discount_amount = int(base_total * discount_rate)
    final_price = base_total - discount_amount

    # 5. 예매 내역 및 결제 금액 표시
    st.markdown("### 💳 예매 내역 및 결제 금액")
    
    m_col1, m_col2, m_col3 = st.columns(3)
    with m_col1:
        st.markdown(f"<p style='color: gray; margin-bottom: 0px;'>총 관람 인원</p><h2 style='margin-top: 0px;'>{total_people} 명</h2>", unsafe_allow_html=True)
    with m_col2:
        st.markdown(f"<p style='color: gray; margin-bottom: 0px;'>기본 총금액</p><h2 style='margin-top: 0px;'>{base_total:,} 원</h2>", unsafe_allow_html=True)
    with m_col3:
        st.markdown(f"<p style='color: gray; margin-bottom: 0px;'>최종 결제 금액</p><h2 style='margin-top: 0px;'>{final_price:,} 원</h2>", unsafe_allow_html=True)
        
    st.info("💡 4인 이상 관람 시 15% 또는 제휴카드 결제 시 20% 할인 혜택을 받으실 수 있습니다.")