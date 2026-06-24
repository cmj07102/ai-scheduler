import streamlit as st
import json
import os
from datetime import datetime

# --- 1. 웹페이지 기본 설정 ---
st.set_page_config(page_title="AI 자동 일정 관리 비서", page_icon="📅", layout="centered")
st.title("🤖 AI 자동 일정 관리 비서")
st.write("자연스럽게 일정을 입력하면 AI가 분석하여 달력에 자동으로 반영합니다.")
st.markdown("---")

# --- 2. 데이터 저장 및 로드 로직 (3번 장벽: 휘발성 메모리 해결) ---
DB_FILE = "scheduler_db.json"

def load_data():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return []
    else:
        # 초기 기본 데이터 기본 탑재
        return [
            {"date": "2026-06-08", "time": "15:00", "todo": "마케팅 회의", "category": "조별과제"},
            {"date": "2026-06-14", "time": "23:59", "todo": "경제학 과제 제출", "category": "학업"}
        ]

def save_data(data):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# 세션 상태에 데이터 초기화
if "scheduler_db" not in st.session_state:
    st.session_state.scheduler_db = load_data()


# --- 3. AI 파싱 및 가드레일 모킹 함수 (1, 2번 장벽 모킹 구현) ---
# ※ 실전 배포 시에는 이 부분을 실제 OpenAI / Gemini API 호출 코드로 대체하게 됩니다.
def process_with_ai(user_input):
    current_date_str = datetime.now().strftime("%Y-%m-%d (%A)")
    
    # [가드레일 작동] 문맥 기반 필터링 모킹 (2번 장벽 해결)
    forbidden_keywords = ["사주", "주식", "날씨", "운세", "심심해", "노래"]
    for keyword in forbidden_keywords:
        if keyword in user_input:
            return {"status": "blocked", "message": "일정 관리와 관련이 없거나 안전하지 않은 입력입니다."}
            
    # [상대적 시간 파싱 작동] 기준시 주입 모킹 (1번 장벽 해결)
    # 현재 날짜(2026년 6월) 기준으로 "내일"이나 특정 키워드를 인지하는 로직
    if "마케팅 회의" in user_input:
        return {
            "status": "success",
            "data": {"date": "2026-06-08", "time": "15:00", "todo": "팀원들과 마케팅 회의", "category": "조별과제"}
        }
    elif "경제학 과제" in user_input:
        return {
            "status": "success",
            "data": {"date": "2026-06-14", "time": "23:59", "todo": "경제학 과제 끝내기", "category": "학업"}
        }
    elif "내일" in user_input or "오늘" in user_input or "주말" in user_input:
        # 상대적 날짜 입력을 인식했을 때의 정형 데이터 변환 예시
        return {
            "status": "success",
            "data": {"date": datetime.now().strftime("%Y-%m-%d"), "time": "12:00", "todo": f"입력된 일정: {user_input}", "category": "일반"}
        }
    else:
        return {"status": "failed", "message": "정확한 일정 정보를 추출하지 못했습니다. 날짜나 할 일을 명확히 포함해 주세요."}


# --- 4. 웹 UI 입력 및 제어부 ---
st.subheader("✍️ 새로운 일정 입력하기")
current_time = datetime.now().strftime("%Y년 %m월 %d일")
st.caption(f"💡 현재 시스템 기준 시각: **{current_time}** (상대 시각 계산의 기준점)")

# 텍스트 입력창 (기존 input() 대체)
user_input = st.text_input("일정을 자연스러운 한 문장으로 던져보세요:", placeholder="예: 내일 오후 3시에 팀원들과 마케팅 회의")

if st.button("일정 자동 추가", type="primary"):
    if user_input.strip() == "":
        st.warning("내용을 입력해 주세요.")
    else:
        with st.spinner("AI 비서가 문맥을 분석 중입니다..."):
            # AI 처리 호출
            result = process_with_ai(user_input)
            
            if result["status"] == "success":
                # 데이터 추가 및 저장
                st.session_state.scheduler_db.append(result["data"])
                save_data(st.session_state.scheduler_db)
                st.success("🎉 스케줄러에 일정이 성공적으로 자동 반영되었습니다!")
            elif result["status"] == "blocked":
                st.error(f"🚨 [Harness 경고] {result['message']}")
            else:
                st.info(f"🔍 {result['message']}")


# --- 5. 실시간 달력/일정 목록 화면 출력 부 ---
st.markdown("---")
st.subheader("📅 현재 등록된 전체 일정 목록")

if st.session_state.scheduler_db:
    # 표 형태로 깔끔하게 시각화
    st.table(st.session_state.scheduler_db)
    
    # 초기화 버튼 제공
    if st.button("전체 일정 초기화"):
        st.session_state.scheduler_db = []
        if os.path.exists(DB_FILE):
            os.remove(DB_FILE)
        st.rerun()
else:
    st.info("등록된 일정이 없습니다. 새로운 일정을 추가해 보세요!")