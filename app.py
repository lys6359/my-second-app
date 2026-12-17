import urllib.parse
from datetime import datetime
import streamlit as st

st.set_page_config(page_title="今晚喝一杯", page_icon="🍻", layout="centered")

if "verified_age" not in st.session_state:
    st.session_state.verified_age = False

if "sessions" not in st.session_state:
    st.session_state.sessions = [
        {
            "id": 1,
            "title": "下班轻松喝两杯啤酒塔",
            "area": "市区 Bistro",
            "time": "今晚 20:30",
            "budget": "RM 40–60 / 人",
            "bill": "AA 平摊",
            "max_people": 6,
            "joined": ["阿明", "Kelly"],
            "note": "不劝酒，可点无酒精饮料",
            "whatsapp": "60123456789",
        }
    ]

st.title("🍻 今晚喝一杯（MVP）")

if not st.session_state.verified_age:
    st.info("本平台仅限年满 21 岁用户使用，请理性饮酒、切勿酒驾。")
    if st.button("我已年满 21 岁，进入酒局列表", type="primary"):
        st.session_state.verified_age = True
        st.rerun()
    st.stop()

tab_list, tab_create = st.tabs(["附近酒局", "发起新局"])

with tab_create:
    with st.form("create_session", clear_on_submit=True):
        title = st.text_input("酒局标题", placeholder="例如：周五精酿探店小酌")
        area = st.text_input("商圈 / 店名", placeholder="例如：Fajar 一带 Bistro")
        time_str = st.text_input("时间", value=datetime.now().strftime("今晚 %H:%M"))
        budget = st.selectbox("人均预算", ["RM 30 以下", "RM 40–60 / 人", "RM 60–100 / 人", "RM 100+"])
        bill = st.selectbox("买单方式", ["AA 平摊", "各付各的", "局主请客"])
        max_people = st.slider("人数上限", 2, 12, 6)
        host_name = st.text_input("你的昵称")
        whatsapp = st.text_input("联系 WhatsApp（含国码，如 60123456789）")
        note = st.text_input("备注", value="不劝酒，散场各自叫车")
        submitted = st.form_submit_button("发布酒局", type="primary")

    if submitted:
        if not title or not area or not host_name:
            st.error("请把标题、地点和昵称填完整。")
        else:
            new_id = max(item["id"] for item in st.session_state.sessions) + 1
            st.session_state.sessions.insert(
                0,
                {
                    "id": new_id,
                    "title": title,
                    "area": area,
                    "time": time_str,
                    "budget": budget,
                    "bill": bill,
                    "max_people": max_people,
                    "joined": [host_name],
                    "note": note,
                    "whatsapp": "".join(ch for ch in whatsapp if ch.isdigit()),
                },
            )
            st.success("发布成功，切到「附近酒局」就能看到。")

with tab_list:
    guest_name = st.text_input("报名用的昵称", placeholder="输入昵称后点下方加入")
    only_open = st.checkbox("只看还有空位的局", value=True)

    for s in st.session_state.sessions:
        spots_left = s["max_people"] - len(s["joined"])
        if only_open and spots_left <= 0:
            continue

        with st.container(border=True):
            st.subheader(s["title"])
            st.caption(f"📍 {s['area']} ｜ 🕒 {s['time']} ｜ 💰 {s['budget']}（{s['bill']}）")
            st.write(f"已加入（{len(s['joined'])}/{s['max_people']}）：{', '.join(s['joined'])}")
            st.write(f"备注：{s['note']}")

            col1, col2 = st.columns(2)
            with col1:
                if spots_left > 0 and st.button(f"加入酒局（剩 {spots_left} 位）", key=f"join_{s['id']}"):
                    if not guest_name.strip():
                        st.warning("请先在上方输入你的昵称。")
                    elif guest_name.strip() in s["joined"]:
                        st.info("你已经在这个局里了。")
                    else:
                        s["joined"].append(guest_name.strip())
                        st.rerun()
            with col2:
                if s["whatsapp"]:
                    msg = urllib.parse.quote(
                        f"嗨，我想报名「{s['title']}」（{s['time']}，{s['area']}），昵称：{guest_name or '新朋友'}"
                    )
                    st.link_button("WhatsApp 联系局主", f"https://wa.me/{s['whatsapp']}?text={msg}")
