import json
from datetime import datetime
from pathlib import Path
from urllib.parse import quote
from zoneinfo import ZoneInfo
import streamlit as st

st.set_page_config(page_title="斗湖免抽成點餐系統", page_icon="🍗", layout="centered")

DEFAULT_SHOPS = {
    "ali_chicken": {
        "shop_id": "ali_chicken",
        "active": True,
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
            {"id": "m01", "name": "香脆炸雞腿飯 / Crispy Drumstick Rice", "price": 12.9},
            {"id": "m02", "name": "雙拼雞排便當 / Double Chicken Cutlet", "price": 16.5},
            {"id": "d01", "name": "冰檸檬茶 / Iced Lemon Tea", "price": 4.5},
        ],
    },
    "sinon_bake": {
        "shop_id": "sinon_bake",
        "active": True,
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
            {"id": "b01", "name": "巴斯克起司蛋糕 (6吋) / Burnt Cheesecake", "price": 48.0},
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
    st.title("斗湖免抽成美食目錄")
    st.caption("0% 平台抽成 · 訂單直通店家 WhatsApp · 配送由店家 Runner 或自取安排")
    for sid, s in shops.items():
        if not s.get("active", True):
            continue
        badge = "🟢 營業中" if is_open(s) else "🔴 休息中"
        with st.container(border=True):
            c1, c2 = st.columns((3, 1))
            with c1:
                st.subheader(s["name"])
                st.caption(f"{badge} · {s.get('address', '')}")
            with c2:
                if st.button("進入點餐", key=f"go_{sid}", use_container_width=True):
                    st.query_params["shop"] = sid
                    st.rerun()
    st.caption("Tawau Zero-Commission Ordering")
    st.stop()

shop = shops.get(shop_id)
if not shop or not shop.get("active", True):
    st.error("找不到此店家或暫停服務中")
    st.stop()

opened = is_open(shop)
st.title(shop["name"])
st.caption(f"{'🟢 營業中' if opened else '🔴 休息中'} · {shop.get('address', '')}")

cart = []
subtotal = 0.0
for item in shop.get("items", []):
    with st.container(border=True):
        c1, c2 = st.columns((3, 1))
        with c1:
            st.markdown(f"**{item['name']}** — RM {float(item['price']):.2f}")
        with c2:
            qty = st.number_input("數量", 0, 50, 0, key=f"q_{shop_id}_{item['id']}")
        if qty > 0:
            line = round(float(item["price"]) * qty, 2)
            subtotal = round(subtotal + line, 2)
            cart.append((item["name"], qty, line))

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
total_text = f"RM {total:.2f}" + (" + Runner Fee" if fee_tbd else "")

st.markdown(f"### 應付總額：{total_text}")
st.caption(f"DuitNow 戶名：{shop.get('duitnow_holder', '')}（付款後請把收據截圖發到 WhatsApp）")

ref = datetime.now(ZoneInfo("Asia/Kuching")).strftime("%m%d%H%M")
lines = [
    f"[網頁點餐 #{ref}] {shop['name']}",
    f"顧客: {name.strip()}",
    f"方式: {mode}",
]
if zone_name:
    lines.append(f"區域: {zone_name}")
if address.strip():
    lines.append(f"地址: {address.strip()}")
lines.append("----------------")
for item_name, qty, line in cart:
    lines.append(f"• {item_name} x{qty} = RM {line:.2f}")
lines.append("----------------")
lines.append(f"總計: {total_text}")
if note.strip():
    lines.append(f"備註: {note.strip()}")

wa_num = "".join(ch for ch in shop.get("whatsapp", "") if ch.isdigit())
wa_url = f"https://wa.me/{wa_num}?text={quote(chr(10).join(lines))}"

if opened and cart and name.strip() and ("外送" not in mode or address.strip()):
    st.link_button("透過 WhatsApp 送出訂單", wa_url, type="primary", use_container_width=True)
else:
    st.info("請選擇餐點並填寫稱呼（外送需填地址）")

st.caption("Tawau Zero-Commission Ordering")
