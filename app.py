import streamlit as st
from datetime import datetime, timedelta
import time

# 페이지 설정
st.set_page_config(
    page_title="기기 대여 시스템",
    page_icon="💻",
    layout="wide"
)

# 세션 상태 초기화
if 'available_devices' not in st.session_state:
    st.session_state.available_devices = [
        "노트북-001",
        "노트북-002", 
        "노트북-003",
        "패드-001",
        "패드-002"
    ]

if 'rented_devices' not in st.session_state:
    st.session_state.rented_devices = {}  # {기기명: {start_time, end_time, user}}

if 'time_slots' not in st.session_state:
    # 기본 시간대 설정 (1시간 단위, 09:00 ~ 18:00)
    st.session_state.time_slots = [
        "09:00-10:00",
        "10:00-11:00",
        "11:00-12:00",
        "12:00-13:00",
        "13:00-14:00",
        "14:00-15:00",
        "15:00-16:00",
        "16:00-17:00",
        "17:00-18:00"
    ]

if 'user_name' not in st.session_state:
    st.session_state.user_name = ""

if 'rental_message' not in st.session_state:
    st.session_state.rental_message = ""

if 'return_message' not in st.session_state:
    st.session_state.return_message = ""

if 'rental_history' not in st.session_state:
    st.session_state.rental_history = []  # [{device, user, action, start_time, end_time, timestamp}]

# 헤더
st.title("💻 학교 기기 대여 시스템")
st.markdown("---")

# 통계 영역
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("전체 기기 수", len(st.session_state.available_devices) + len(st.session_state.rented_devices))
with col2:
    st.metric("대여 가능", len(st.session_state.available_devices))
with col3:
    st.metric("대여 중", len(st.session_state.rented_devices))

st.markdown("---")

# 사용자 이름 입력
st.subheader("👤 사용자 정보")
user_input = st.text_input("이름을 입력하세요", value=st.session_state.user_name, key="user_input")
if user_input:
    st.session_state.user_name = user_input
    st.success(f"안녕하세요, {st.session_state.user_name}님!")

st.markdown("---")

# 대여 섹션
st.subheader("📋 기기 대여")

if not st.session_state.user_name:
    st.warning("⚠️ 먼저 이름을 입력해주세요.")
else:
    if len(st.session_state.available_devices) == 0:
        st.info("현재 대여 가능한 기기가 없습니다.")
    else:
        # 기기 선택
        selected_device = st.selectbox(
            "대여할 기기를 선택하세요",
            options=st.session_state.available_devices,
            key="device_select"
        )
        
        if selected_device:
            # 시간대 선택
            st.write("**대여 가능한 시간대를 선택하세요:**")
            
            # 현재 시간 기준으로 대여 가능한 시간대 필터링
            current_time = datetime.now()
            available_slots = []
            
            for slot in st.session_state.time_slots:
                try:
                    start_str, end_str = slot.split("-")
                    start_hour, start_min = map(int, start_str.split(":"))
                    end_hour, end_min = map(int, end_str.split(":"))
                    
                    slot_start = current_time.replace(hour=start_hour, minute=start_min, second=0, microsecond=0)
                    slot_end = current_time.replace(hour=end_hour, minute=end_min, second=0, microsecond=0)
                    
                    # 오늘 날짜의 시간대만 표시 (현재 시간 이후)
                    if slot_start.date() == current_time.date() and slot_end > current_time:
                        available_slots.append(slot)
                    # 내일 이후 시간대도 표시 가능하도록
                    elif slot_start.date() > current_time.date():
                        available_slots.append(slot)
                except (ValueError, AttributeError) as e:
                    # 시간 파싱 오류 시 해당 슬롯 건너뛰기
                    continue
            
            if len(available_slots) == 0:
                st.warning("오늘 대여 가능한 시간대가 없습니다.")
                selected_time = None
            else:
                selected_time = st.radio(
                    "시간대 선택",
                    options=available_slots,
                    key="time_select"
                )
            
            # 대여 버튼 (시간대가 선택된 경우에만 표시)
            if len(available_slots) > 0 and selected_time:
                col_rent1, col_rent2 = st.columns([1, 4])
                with col_rent1:
                    rent_button = st.button("✅ 대여하기", type="primary", key="rent_btn")
                
                if rent_button and selected_time:
                    # 중복 대여 확인
                    if selected_device in st.session_state.rented_devices:
                        st.session_state.rental_message = "error"
                        st.error("❌ 이미 대여되었습니다.")
                    else:
                        try:
                            # 대여 처리
                            start_str, end_str = selected_time.split("-")
                            start_hour, start_min = map(int, start_str.split(":"))
                            end_hour, end_min = map(int, end_str.split(":"))
                            
                            current_time = datetime.now()
                            rental_start = current_time.replace(hour=start_hour, minute=start_min, second=0, microsecond=0)
                            rental_end = current_time.replace(hour=end_hour, minute=end_min, second=0, microsecond=0)
                            
                            # 오늘 날짜가 아니면 내일로 설정
                            if rental_start.date() < current_time.date():
                                rental_start += timedelta(days=1)
                                rental_end += timedelta(days=1)
                            
                            st.session_state.rented_devices[selected_device] = {
                                'start_time': rental_start,
                                'end_time': rental_end,
                                'user': st.session_state.user_name
                            }
                            
                            st.session_state.rental_history.insert(0, {
                                'device': selected_device,
                                'user': st.session_state.user_name,
                                'action': 'rent',
                                'start_time': rental_start,
                                'end_time': rental_end,
                                'timestamp': datetime.now()
                            })

                            # 대여 가능 목록에서 제거
                            if selected_device in st.session_state.available_devices:
                                st.session_state.available_devices.remove(selected_device)
                            st.session_state.rental_message = "success"
                            st.success(f"✅ {selected_device} 기기를 {selected_time} 시간대에 대여했습니다!")
                            st.rerun()
                        except (ValueError, AttributeError) as e:
                            st.error(f"❌ 대여 처리 중 오류가 발생했습니다: {str(e)}")

st.markdown("---")

# 대여 중인 기기 목록
st.subheader("📦 대여 중인 기기")

if len(st.session_state.rented_devices) == 0:
    st.info("현재 대여 중인 기기가 없습니다.")
else:
    current_time = datetime.now()
    
    for device_name, rental_info in list(st.session_state.rented_devices.items()):
        with st.container():
            col_info1, col_info2, col_info3 = st.columns([3, 2, 1])
            
            with col_info1:
                user = rental_info['user']
                start_time = rental_info['start_time']
                end_time = rental_info['end_time']
                
                # 시간 포맷팅
                start_str = start_time.strftime("%Y-%m-%d %H:%M")
                end_str = end_time.strftime("%Y-%m-%d %H:%M")
                
                st.write(f"**{device_name}**")
                st.write(f"👤 사용자: {user}")
                st.write(f"⏰ 대여 시간: {start_str} ~ {end_str}")
            
            with col_info2:
                # 반납 시간 경과 확인
                if current_time > end_time:
                    st.error("⚠️ 반납 시간이 지났습니다!")
                    st.warning(f"**{user}님, 사용한 기기를 반납하세요!**")
                else:
                    try:
                        remaining = end_time - current_time
                        if remaining.total_seconds() > 0:
                            hours = int(remaining.total_seconds() // 3600)
                            minutes = int((remaining.total_seconds() % 3600) // 60)
                            st.info(f"⏳ 남은 시간: {hours}시간 {minutes}분")
                        else:
                            st.error("⚠️ 반납 시간이 지났습니다!")
                            st.warning(f"**{user}님, 사용한 기기를 반납하세요!**")
                    except Exception as e:
                        st.error("시간 계산 오류")
            
            with col_info3:
                # 반납 버튼 (본인이 대여한 기기만 반납 가능)
                if user == st.session_state.user_name:
                    return_key = f"return_{device_name}"
                    if st.button("🔄 반납하기", key=return_key):
                        # 반납 처리
                        st.session_state.available_devices.append(device_name)
                        del st.session_state.rented_devices[device_name]
                        st.session_state.rental_history.insert(0, {
                            'device': device_name,
                            'user': user,
                            'action': 'return',
                            'start_time': start_time,
                            'end_time': end_time,
                            'timestamp': datetime.now()
                        })
                        st.session_state.return_message = "success"
                        st.success(f"✅ {device_name} 기기 반납이 완료되었습니다!")
                        st.rerun()
                else:
                    st.write("")
                    st.caption("(다른 사용자)")
            
            st.markdown("---")

# 대여 기록
st.subheader("🕑 대여 기록")

if len(st.session_state.rental_history) == 0:
    st.info("아직 대여 기록이 없습니다.")
else:
    current_user_only = st.toggle("내 기록만 보기", value=bool(st.session_state.user_name))

    for history in st.session_state.rental_history:
        if current_user_only and history['user'] != st.session_state.user_name:
            continue

        action_label = "대여" if history['action'] == 'rent' else "반납"
        action_icon = "📥" if history['action'] == 'rent' else "📤"
        start_str = history['start_time'].strftime("%Y-%m-%d %H:%M")
        end_str = history['end_time'].strftime("%Y-%m-%d %H:%M")
        timestamp_str = history['timestamp'].strftime("%Y-%m-%d %H:%M:%S")

        with st.container():
            st.write(f"{action_icon} **{history['device']}** | {action_label}자: {history['user']} | ⏰ {start_str} ~ {end_str}")
            st.caption(f"기록 시각: {timestamp_str}")
            st.markdown("---")

# 하단 안내
st.markdown("---")
st.markdown("### 📌 안내사항")
st.markdown("""
- 대여 가능한 시간대는 09:00 ~ 18:00입니다.
- 반납 시간을 지키지 않으면 경고 메시지가 표시됩니다.
- 본인이 대여한 기기만 반납할 수 있습니다.
- 페이지를 새로고침하면 세션이 초기화됩니다.
""")

