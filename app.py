import json
from datetime import datetime
from pathlib import Path
from urllib.parse import quote
from zoneinfo import ZoneInfo
import streamlit as st

st.set_page_config(
    page_title="斗湖免抽成點餐系統 | Tawau Zero-Commission Order",
    page_icon="🍗",
    layout="centered",
)

LANG_LABELS = {"zh": "中文", "en": "EN", "ms": "BM"}

UI_TEXT = {
    "zh": {
        "dir_title": "斗湖免抽成美食目錄",
        "dir_sub": "0% 平台抽成 · 訂單直通店家 WhatsApp · 配送由店家 Runner 或自取安排",
        "enter_shop": "進入點餐",
        "open_now": "營業中",
        "closed_now": "休息中",
        "sold_out": "已售完",
        "menu": "菜單",
        "qty": "數量",
        "option": "口味 / 加料",
        "fulfillment": "取餐方式",
        "pickup": "外帶自取 (RM 0.00)",
        "dine_in": "內用",
        "delivery": "外送（店家 Runner）",
        "table_no": "桌號",
        "zone": "斗湖外送區域",
        "quote_later": "下單後 WhatsApp 確認運費",
        "address": "詳細地址 / 地標",
        "customer_name": "聯絡人稱呼",
        "coupon": "優惠碼（選填）",
        "coupon_ok": "已套用優惠碼",
        "coupon_bad": "優惠碼無效或未達低消",
        "note": "備註（如：少冰、加辣、餐具）",
        "summary": "訂單明細",
        "subtotal": "餐點小計",
        "discount": "優惠折抵",
        "delivery_fee": "外送運費",
        "total": "應付總額",
        "duitnow": "DuitNow 轉帳參考（付款後請把收據截圖發到 WhatsApp）",
        "empty_cart": "請先選擇至少 1 項餐點",
        "need_name": "請填寫聯絡人稱呼",
        "need_addr": "請填寫外送地址",
        "send_wa": "透過 WhatsApp 送出訂單",
        "closed_tip": "目前非營業時間，暫停接單",
        "paused_tip": "此店家點餐頁面暫停服務中",
        "not_found": "找不到此店家設定",
        "disclaimer": "交易收款與配送均由各店家自行負責，本頁不代收款、不抽單筆佣金。",
    },
    "en": {
        "dir_title": "Tawau Zero-Commission Food Directory",
        "dir_sub": "0% commission · Direct to shop WhatsApp · Pickup or shop runner delivery",
        "enter_shop": "Order Now",
        "open_now": "Open Now",
        "closed_now": "Closed",
        "sold_out": "Sold Out",
        "menu": "Menu",
        "qty": "Qty",
        "option": "Option / Add-on",
        "fulfillment": "Fulfillment",
        "pickup": "Self Pick-up (RM 0.00)",
        "dine_in": "Dine-in",
        "delivery": "Delivery (Shop Runner)",
        "table_no": "Table No.",
        "zone": "Tawau Delivery Area",
        "quote_later": "Confirm delivery fee on WhatsApp",
        "address": "Delivery Address / Landmark",
        "customer_name": "Your Name",
        "coupon": "Promo Code (Optional)",
        "coupon_ok": "Promo applied",
        "coupon_bad": "Invalid code or below min spend",
        "note": "Remarks (e.g. less ice, extra spicy)",
        "summary": "Order Summary",
        "subtotal": "Subtotal",
        "discount": "Discount",
        "delivery_fee": "Delivery Fee",
        "total": "Total",
        "duitnow": "DuitNow Transfer Info (Send receipt screenshot in WhatsApp)",
        "empty_cart": "Please select at least 1 item",
        "need_name": "Please enter your name",
        "need_addr": "Please enter your delivery address",
        "send_wa": "Send Order via WhatsApp",
        "closed_tip": "Shop is currently closed for orders",
        "paused_tip": "This ordering page is currently paused",
        "not_found": "Shop configuration not found",
        "disclaimer": "Payment and delivery are handled directly by each merchant with zero commission.",
    },
    "ms": {
        "dir_title": "Direktori Makanan Tanpa Komisen Tawau",
        "dir_sub": "0% komisen · Terus ke WhatsApp kedai · Ambil sendiri atau runner kedai",
        "enter_shop": "Pesan Sekarang",
        "open_now": "Buka Sekarang",
        "closed_now": "Tutup",
        "sold_out": "Habis",
        "menu": "Menu",
        "qty": "Kuantiti",
        "option": "Pilihan / Tambahan",
        "fulfillment": "Cara Terima",
        "pickup": "Ambil Sendiri (RM 0.00)",
        "dine_in": "Makan Di Sini",
        "delivery": "Penghantaran (Runner Kedai)",
        "table_no": "No. Meja",
        "zone": "Kawasan Penghantaran Tawau",
        "quote_later": "Sahkan caj runner di WhatsApp",
        "address": "Alamat / Mercu Tanda",
        "customer_name": "Nama Anda",
        "coupon": "Kod Promo (Pilihan)",
        "coupon_ok": "Kod promo digunakan",
        "coupon_bad": "Kod tidak sah atau belum cukup minimum",
        "note": "Nota (cth: kurang manis, pedas)",
        "summary": "Ringkasan Pesanan",
        "subtotal": "Jumlah Kecil",
        "discount": "Diskaun",
        "delivery_fee": "Caj Penghantaran",
        "total": "Jumlah Perlu Dibayar",
        "duitnow": "Maklumat DuitNow (Hantar tangkap layar resit di WhatsApp)",
        "empty_cart": "Sila pilih sekurang-kurangnya 1 menu",
        "need_name": "Sila masukkan nama anda",
        "need_addr": "Sila masukkan alamat penghantaran",
        "send_wa": "Hantar Pesanan ke WhatsApp",
        "closed_tip": "Kedai sedang tutup buat masa ini",
        "paused_tip": "Halaman pesanan ini dihentikan sementara",
        "not_found": "Tetapan kedai tidak ditemui",
        "disclaimer": "Bayaran dan penghantaran diurus terus oleh peniaga tanpa komisen.",
    },
}

DEFAULT_SHOPS_JSON = r"""
{
  "ali_chicken": {
    "shop_id": "ali_chicken",
    "active": true,
    "featured": true,
    "category_tag": "炸雞快餐 / Fried Chicken",
    "name": {
      "zh": "阿里招牌炸雞",
      "en": "Ali's Crispy Fried Chicken",
      "ms": "Ayam Goreng Rangup Ali"
    },
    "contact": {
      "whatsapp": "60123456789",
      "address": "TB 123, Fajar Commercial Complex, 91000 Tawau, Sabah"
    },
    "schedule": {
      "timezone": "Asia/Kuching",
      "open_time": "00:00",
      "close_time": "23:59",
      "closed_days": [],
      "manual_override": "auto"
    },
    "payment": {
      "currency": "RM",
      "duitnow_qr_image": "images/ali_chicken/duitnow_qr.jpg",
      "duitnow_holder": "ALI ENTERPRISE"
    },
    "fulfillment": {
      "allow_pickup": true,
      "allow_dine_in": true,
      "allow_delivery": true,
      "delivery_zones": [
        {"zone": "Fajar / Sabindo / Bandar Tawau", "fee": 3.0},
        {"zone": "Sin On / Kuhara / Jalan Apas", "fee": 5.0},
        {"zone": "Batu 4 / Sri Indah", "fee": null}
      ]
    },
    "coupons": [
      {"code": "TAWAU5", "type": "fixed", "value": 5.0, "min_spend": 30.0, "active": true},
      {"code": "OPEN10", "type": "percent", "value": 10, "min_spend": 25.0, "active": true}
    ],
    "categories": [
      {
        "id": "mains",
        "name": {"zh": "招牌主餐", "en": "Signature Mains", "ms": "Hidangan Utama"},
        "items": [
          {
            "id": "m01",
            "name": {
              "zh": "香脆炸雞腿飯",
              "en": "Crispy Drumstick Rice",
              "ms": "Nasi Paha Ayam Goreng"
            },
            "price": 12.9,
            "image": "images/ali_chicken/crispy_chicken.jpg",
            "available": true,
            "options": [
              {"label": "原味 / Original", "extra": 0.0},
              {"label": "辣味 / Spicy", "extra": 0.0},
              {"label": "加芝士醬 / Extra Cheese", "extra": 2.0}
            ]
          },
          {
            "id": "m02",
            "name": {
              "zh": "雙拼雞排便當",
              "en": "Double Chicken Cutlet Box",
              "ms": "Set Ayam Gunting Berganda"
            },
            "price": 16.5,
            "image": "",
            "available": true,
            "options": [
              {"label": "椒鹽 / Pepper Salt", "extra": 0.0},
              {"label": "麻辣 / Mala", "extra": 1.0}
            ]
          }
        ]
      },
      {
        "id": "drinks",
        "name": {"zh": "飲料", "en": "Drinks", "ms": "Minuman"},
        "items": [
          {
            "id": "d01",
            "name": {
              "zh": "冰檸檬茶",
              "en": "Iced Lemon Tea",
              "ms": "Teh O Ais Limau"
            },
            "price": 4.5,
            "image": "images/ali_chicken/teh_o_ice.jpg",
            "available": true,
            "options": [
              {"label": "正常冰 / Normal Ice", "extra": 0.0},
              {"label": "少冰少甜 / Kurang Manis", "extra": 0.0}
            ]
          }
        ]
      }
    ]
  },
  "sinon_bake": {
    "shop_id": "sinon_bake",
    "active": true,
    "featured": false,
    "category_tag": "居家烘焙 / Home Bakery",
    "name": {
      "zh": "新安手作烘焙坊",
      "en": "Sin On Home Bakery",
      "ms": "Bakeri Rumah Sin On"
    },
    "contact": {
      "whatsapp": "60198765432",
      "address": "Taman Sin On, 91000 Tawau, Sabah"
    },
    "schedule": {
      "timezone": "Asia/Kuching",
      "open_time": "00:00",
      "close_time": "23:59",
      "closed_days": [],
      "manual_override": "auto"
    },
    "payment": {
      "currency": "RM",
      "duitnow_qr_image": "",
      "duitnow_holder": "SIN ON BAKE STUDIO"
    },
    "fulfillment": {
      "allow_pickup": true,
      "allow_dine_in": false,
      "allow_delivery": true,
      "delivery_zones": [
        {"zone": "Sin On / Kuhara", "fee": 3.0},
        {"zone": "Fajar / Sabindo", "fee": 5.0}
      ]
    },
    "coupons": [],
    "categories": [
      {
        "id": "cakes",
        "name": {"zh": "當日現烤", "en": "Freshly Baked", "ms": "Bakar Segar"},
        "items": [
          {
            "id": "b01",
            "name": {
              "zh": "巴斯克焦香起司蛋糕 (6吋)",
              "en": "Burnt Cheesecake (6 inch)",
              "ms": "Kek Keju Hangus (6 inci)"
            },
            "price": 48.0,
            "image": "",
            "available": true,
            "options": []
          }
        ]
      }
    ]
  }
}
"""

DEFAULT_SHOPS = json.loads(DEFAULT_SHOPS_JSON)


def load_all_shops():
    shops = dict(DEFAULT_SHOPS)
    shops_dir = Path("shops")
    if shops_dir.exists():
        for path in sorted(shops_dir.glob("*.json")):
            if path.name.startswith("_"):
                continue
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                sid = data.get("shop_id") or path.stem
                shops.update({sid: data})
            except Exception:
