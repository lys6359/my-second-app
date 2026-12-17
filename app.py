import json
from datetime import datetime
from pathlib import Path
from urllib.parse import quote
from zoneinfo import ZoneInfo
import streamlit as st

st.set_page_config(page_title="斗湖免抽成點餐系統", page_icon="🍗", layout="centered")

CUSTOM_CSS = """
<style>
@import url('https://googleapis.com');

.stApp {
    background: linear-gradient(180deg, #FAF6F0 0%, #F2EAE0 100%);
    color: #1C1917;
    font-family: 'Plus Jakarta Sans', 'Noto Sans TC', sans-serif;
}
.block-container {
    max-width: 720px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}
header[data-testid="stHeader"] {
    background: transparent;
}
.hero-card {
    background: linear-gradient(135deg, #0F3D2E 0%, #165A43 60%, #1F6F54 100%);
    color: #FFFDF9;
    padding: 28px 26px;
    border-radius: 24px;
    box-shadow: 0 18px 40px rgba(15, 61, 46, 0.22);
    margin-bottom: 22px;
    position: relative;
    overflow: hidden;
}
.hero-pill {
    display: inline-block;
    background: rgba(255, 255, 255, 0.14);
    border: 1px solid rgba(255, 255, 255, 0.24);
    color: #FDE68A;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.06em;
    padding: 5px 12px;
    border-radius: 999px;
    margin-bottom: 12px;
}
.hero-title {
    font-size: 30px;
    font-weight: 900;
    line-height: 1.2;
    margin: 0 0 8px 0;
    letter-spacing: -0.02em;
}
.hero-sub {
    font-size: 14px;
    color: rgba(255, 253, 249, 0.84);
    margin: 0;
    line-height: 1.55;
}
.tag-open {
    display: inline-block;
    background: #DCFCE7;
    color: #166534;
    font-size: 12px;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 999px;
    margin-right: 6px;
}
.tag-closed {
    display: inline-block;
    background: #FEE2E2;
    color: #991B1B;
    font-size: 12px;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 999px;
    margin-right: 6px;
}
.tag-cat {
    display: inline-block;
    background: #FEF3C7;
    color: #92400E;
    font-size: 12px;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 999px;
}
.shop-name {
    font-size: 19px;
    font-weight: 800;
    color: #1C1917;
    margin: 8px 0 4px 0;
}
.shop-addr {
    font-size: 13px;
    color: #78716C;
    margin: 0;
}
.price-tag {
    font-size: 16px;
    font-weight: 800;
    color: #D9531E;
    margin-top: 2px;
}
.total-box {
    background: #1C1917;
    color: #FFFDF9;
    border-radius: 20px;
    padding: 20px 22px;
    margin: 14px 0 12px 0;
    box-shadow: 0 14px 30px rgba(28, 25, 23, 0.16);
}
.total-label {
    font-size: 12px;
    color: #A8A29E;
    letter-spacing: 0.06em;
    text-transform: uppercase;
}
.total-amount {
    font-size: 28px;
    font-weight: 900;
    color: #FBBF24;
    margin: 2px 0 4px 0;
}
.total-note {
    font-size: 12px;
    color: #D6D3D1;
}
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FFFFFF;
    border: 1px solid rgba(28, 25, 23, 0.08) !important;
    border-radius: 18px !important;
    padding: 14px 16px !important;
    box-shadow: 0 8px 24px rgba(28, 25, 23, 0.05);
    margin-bottom: 10px;
}
.stButton > button {
    background: #1C1917;
    color: #FFFFFF;
    border: none;
    border-radius: 12px;
    font-weight: 700;
    padding: 0.55rem 0.9rem;
}
.stButton > button:hover {
    background: #D9531E;
    color: #FFFFFF;
}
a[data-testid="stLinkButton"] {
    background: linear-gradient(135deg, #16A34A 0%, #15803D 100%) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 14px !important;
    font-weight: 800 !important;
    padding: 0.85rem 1.2rem !important;
    box-shadow: 0 12px 24px rgba(22, 163, 74, 0.28) !important;
}
label, p, span {
    color: #1C1917;
}
.hero-card p, .hero-card span, .hero-card div {
    color: inherit;
}
.total-box div {
    color: inherit;
}
.footer-note {
    text-align: center;
    font-size: 12px;
    color: #78716C;
    margin-top: 22px;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

DEFAULT_SHOPS = {
    "ali_chicken": {
        "shop_id": "ali_chicken",
        "active": True,
        "tag": "炸雞快餐",
        "name": "阿里招牌炸雞 / Ali's Fried Chicken",
        "whatsapp": "60123456789",
        "address": "Fajar Commercial Complex, 91000 Tawau, Sabah",
        "open_time": "00:00",
        "close_time": "23:59",
        "duitnow_holder": "ALI ENTERPRISE",
        "zones": [
            {"zone": "Fajar / Sabindo / Bandar Tawau", "fee": 3.0},
            {"zone": "Sin On / Kuhara / Jalan Apas", "fee": 5.0},
            {"zone": "Batu 4 / Sri Indah (WhatsApp 確認運費)", "fee": None},
        ],
        "items": [
            {"id": "m01", "icon": "🍗", "name": "香脆炸雞腿飯 / Crispy Drumstick Rice", "price": 12.9},
            {"id": "m02", "icon": "🍱", "name": "雙拼雞排便當 / Double Chicken Cutlet", "price": 16.5},
            {"id": "d01", "icon": "🍋", "name": "冰檸檬茶 / Iced Lemon Tea", "price": 4.5},
        ],
    },
    "sinon_bake": {
        "shop_id": "sinon_bake",
        "active": True,
        "tag": "居家烘焙",
        "name": "新安手作烘焙坊 / Sin On Home Bakery",
        "whatsapp": "60198765432",
        "address": "Taman Sin On, 91000 Tawau, Sabah",
        "open_time": "00:00",
        "close_time": "23:59",
        "duitnow_holder": "SIN ON BAKE STUDIO",
        "zones": [
            {"zone": "Sin On / Kuhara", "fee": 3.0},
            {"zone": "Fajar / Sabindo", "fee": 5.0},
        ],
        "items": [
            {"id": "b01", "icon": "🍰", "name": "巴斯克起司蛋糕 (6吋) / Burnt Cheesecake", "price": 48.0},
        ],
    },
}


def load_shops():
    shops = dict(DEFAULT_SHOPS)
    shops_dir = Path("shops")
    if shops_dir.exists():
        for p in sorted(shops_dir.glob("*.json")):
            if p.name.startswith("_"):
                continue
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                shops[data.get("shop_id", p.stem)] = data
            except Exception:
                continue
    return shops


def is_open(shop):
    tz = ZoneInfo("Asia/Kuching")
    now_t = datetime.now(tz).time()
    open_t = datetime.strptime(shop.get("open_time", "00:00"), "%H:%M").time()
    close_t = datetime.strptime(shop.get("close_time", "23:59"), "%H:%M").time()
    if open_t <= close_t:
        return open_t <= now_t <= close_t
    return now_t >= open_t or now_t <= close_t


shops = load_shops()
shop_id = st.query_params.get("shop")

if not shop_id:
    st.markdown(
        """
        <div class="hero-card">
            <div class="hero-pill">TAWAU LOCAL · 0% COMMISSION</div>
            <div class="hero-title">斗湖免抽成美食目錄</div>
            <p class="hero-sub">選好直接送進店家 WhatsApp，不經外送平台抽成，支援自取與店家 Runner 外送。</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    for sid, s in shops.items():
        if not s.get("active", True):
            continue
        opened = is_open(s)
        status_html = (
            '<span class="tag-open">● 營業中</span>'
            if opened
            else '<span class="tag-closed">● 休息中</span>'
        )
        cat_html = f'<span class="tag-cat">{s.get("tag", "在地美食")}</span>'
        with st.container(border=True):
            c1, c2 = st.columns((3.2, 1.1), vertical_alignment="center")
            with c1:
                st.markdown(
                    f'{status_html}{cat_html}'
                    f'<div class="shop-name">{s["name"]}</div>'
                    f'<p class="shop-addr">📍 {s.get("address", "")}</p>',
                    unsafe_allow_html=True,
                )
            with c2:
                if st.button("進入點餐 →", key=f"go_{sid}", use_container_width=True):
                    st.query_params["shop"] = sid
                    st.rerun()
    st.markdown(
        '<div class="footer-note">Tawau Zero-Commission Ordering · 交易與配送由各店家自行負責</div>',
        unsafe_allow_html=True,
    )
    st.stop()

shop = shops.get(shop_id)
if not shop or not shop.get("active", True):
    st.error("找不到此店家或暫停服務中")
    st.stop()

opened = is_open(shop)
status_label = "● 營業中 · GMT+8" if opened else "● 休息中 · GMT+8"
st.markdown(
    f"""
    <div class="hero-card">
        <div class="hero-pill">{status_label}</div>
        <div class="hero-title">{shop["name"]}</div>
        <p class="hero-sub">📍 {shop.get("address", "")}</p>
    </div>
    """,
    unsafe_allow_html=True,
)

cart = []
subtotal = 0.0
for item in shop.get("items", []):
    with st.container(border=True):
        c1, c2 = st.columns((3.2, 1.1), vertical_alignment="center")
        with c1:
            icon = item.get("icon", "🍽️")
            st.markdown(
                f'<div class="shop-name">{icon} {item["name"]}</div>'
                f'<div class="price-tag">RM {float(item["price"]):.2f}</div>',
                unsafe_allow_html=True,
            )
        with c2:
            qty = st.number_input("數量", 0, 50, 0, key=f"q_{shop_id}_{item['id']}")
        if qty > 0:
            line = round(float(item["price"]) * qty, 2)
            subtotal = round(subtotal + line, 2)
            cart.append((item["name"], qty, line))

with st.container(border=True):
    mode = st.radio("取餐方式", ("外帶自取 (RM 0)", "外送（店家 Runner）"), horizontal=True)
    fee = 0.0
    fee_tbd = False
    zone_name = ""
    address = ""

    if "外送" in mode:
        zones = shop.get("zones", [])
        z_idx = st.selectbox(
            "斗湖外送區域",
            range(len(zones)),
            format_func=lambda i: f"{zones[i]['zone']} (+RM {zones[i]['fee']:.2f})"
            if zones[i]["fee"] is not None
            else zones[i]["zone"],
        )
        zone_name = zones[z_idx]["zone"]
        if zones[z_idx]["fee"] is None:
            fee_tbd = True
        else:
            fee = float(zones[z_idx]["fee"])
        address = st.text_input("詳細地址 / 地標")

    name = st.text_input("聯絡人稱呼")
    note = st.text_input("備註（少冰、加辣等）")

total = round(subtotal + fee, 2)
