import os
from datetime import date
from urllib.parse import quote

import streamlit as st
from groq import Groq

# ------------------------------------------------------------------
# SETTINGS (apne hisaab se change karein)
# ------------------------------------------------------------------
STORE_NAME = "Liza Biryani Store"
WHATSAPP_NUMBER = "923001234567"  # country code ke saath, bagair + ke
GROQ_MODEL = "llama-3.3-70b-versatile"  # free Groq model

st.set_page_config(page_title=STORE_NAME, page_icon="🍛", layout="wide")

# ------------------------------------------------------------------
# MENU DATA  (prices PKR mein, yahan se edit karein)
# ------------------------------------------------------------------
DEGH_SIZES = {
    "Choti Degh (10 afraad)": 10,
    "Medium Degh (25 afraad)": 25,
    "Bari Degh (50 afraad)": 50,
    "Shadi Degh (100 afraad)": 100,
}
BASE_PER_PERSON = 120

RICE = {  # per person extra
    "Sella Basmati": 0,
    "Super Kernel Basmati": 20,
    "Steam Basmati": 30,
    "1121 Golden Sella": 40,
}
PROTEIN = {  # per person
    "Chicken": 180,
    "Mutton": 450,
    "Beef": 300,
    "Machli (Fish)": 350,
    "Jhinga (Prawns)": 500,
    "Anda (Egg)": 100,
    "Aloo (Veg)": 80,
}
STYLE = {  # per person
    "Sindhi Biryani": 20,
    "Karachi Biryani": 20,
    "Lahori Biryani": 10,
    "Hyderabadi Dum Biryani": 30,
    "Kachi Yakhni Biryani": 40,
    "Tikka Biryani": 40,
}
FLAVOUR = {  # flat per degh
    "Kewra Essence": 300,
    "Zafran (Saffron)": 800,
    "Gulab Jal (Rose)": 250,
    "Dhungar (Smoky)": 400,
    "Extra Garam Masala": 200,
    "Koi nahi (Classic)": 0,
}
SPICE = ["Halki Mirch", "Medium", "Tez Mirch", "Extra Tez"]

SIDES = {  # price per unit
    "Raita (1 kg)": 300,
    "Salad (1 kg)": 250,
    "Mirchi ka Salan (1 kg)": 600,
    "Zarda (1 kg)": 900,
    "Shami Kabab (6 pcs)": 450,
    "Kheer (1 kg)": 700,
    "Naan (6 pcs)": 240,
    "Cold Drink 1.5L": 280,
}
EXTRAS = {  # price per unit
    "Extra Aloo Bukhara": 250,
    "Extra Aloo (1 kg)": 200,
    "Boiled Anday (6 pcs)": 270,
    "Extra Birista (Fried Onion)": 350,
    "Dry Fruits (Badam/Kishmish)": 900,
    "Hari Mirch & Dhaniya": 100,
    "Extra Meat (1 kg)": 1800,
    "Extra Masala Packet": 150,
}

# ------------------------------------------------------------------
# STYLE  (Pakistani truck-art touch)
# ------------------------------------------------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Nastaliq+Urdu:wght@600&family=Playfair+Display:wght@700;900&display=swap');

.stApp { background: linear-gradient(180deg,#fff8e7 0%,#fdebc8 100%); }

.truck-border {
    border: 6px solid;
    border-image: repeating-linear-gradient(45deg,
        #d4a017 0 12px, #c1121f 12px 24px, #0b6e4f 24px 36px) 6;
    background: radial-gradient(circle at top,#0b6e4f,#064e38);
    padding: 25px 10px; text-align: center; margin-bottom: 20px;
}
.truck-border h1 {
    font-family: 'Playfair Display', serif; color: #ffd166;
    font-size: 3rem; margin: 0; text-shadow: 3px 3px 0 #c1121f;
}
.urdu { font-family: 'Noto Nastaliq Urdu', serif; color: #fff; font-size: 1.8rem; }
.tagline { color: #ffe9a8; letter-spacing: 3px; font-size: 1rem; }
.pattern { color: #ffd166; font-size: 1.4rem; letter-spacing: 8px; }

.section-title {
    font-family: 'Playfair Display', serif; color: #c1121f;
    font-size: 1.6rem; border-bottom: 3px dashed #d4a017;
    padding-bottom: 4px; margin: 18px 0 10px 0;
}
.total-box {
    background: #0b6e4f; color: #ffd166; padding: 18px; text-align: center;
    border: 4px double #ffd166; border-radius: 12px;
    font-size: 2rem; font-family: 'Playfair Display', serif;
}
.stButton>button, .stDownloadButton>button, .stLinkButton>a {
    background: #c1121f; color: white; border: 2px solid #ffd166;
    border-radius: 10px; font-weight: 700;
}
</style>
<div class="truck-border">
    <div class="pattern">✦ ❖ ✦ ❖ ✦ ❖ ✦</div>
    <h1>🍛 Liza Biryani Store 🍛</h1>
    <div class="urdu">لیزا بریانی اسٹور</div>
    <div class="tagline">DEGH WALI ASLI DESI BIRYANI</div>
    <div class="pattern">✦ ❖ ✦ ❖ ✦ ❖ ✦</div>
</div>
""",
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------
# SIDEBAR: customer details
# ------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 👤 Customer Details")
    cust_name = st.text_input("Naam")
    cust_phone = st.text_input("Phone Number")
    cust_addr = st.text_area("Address")
    cust_date = st.date_input("Delivery Date", min_value=date.today())
    st.info("🌶️ Degh order kam az kam 1 din pehle dein.")

tab1, tab2, tab3 = st.tabs(["🍲 Degh Banayein", "🧾 Order Summary", "🤖 AI Chef Corner"])

# ------------------------------------------------------------------
# TAB 1: build the order
# ------------------------------------------------------------------
with tab1:
    st.markdown('<div class="section-title">1. Degh ka Size</div>', unsafe_allow_html=True)
    size_name = st.radio("Size chunein", list(DEGH_SIZES), horizontal=True)
    persons = DEGH_SIZES[size_name]

    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="section-title">2. Chawal ki Qisam 🌾</div>', unsafe_allow_html=True)
        rice = st.selectbox("Rice", list(RICE))
        st.markdown('<div class="section-title">3. Protein 🍗</div>', unsafe_allow_html=True)
        protein = st.selectbox("Protein", list(PROTEIN))
    with c2:
        st.markdown('<div class="section-title">4. Biryani Style 🍛</div>', unsafe_allow_html=True)
        style = st.selectbox("Style", list(STYLE))
        st.markdown('<div class="section-title">5. Flavour Essence ✨</div>', unsafe_allow_html=True)
        flavour = st.selectbox("Essence", list(FLAVOUR))

    st.markdown('<div class="section-title">6. Mirch ka Level 🌶️</div>', unsafe_allow_html=True)
    spice = st.select_slider("Spice", options=SPICE, value="Medium")

    st.markdown('<div class="section-title">7. Side Ons 🥗</div>', unsafe_allow_html=True)
    side_qty = {}
    cols = st.columns(4)
    for i, (name, price) in enumerate(SIDES.items()):
        with cols[i % 4]:
            side_qty[name] = st.number_input(f"{name}\nRs {price}", 0, 20, 0, key=f"s_{name}")

    st.markdown('<div class="section-title">8. Extra Ingredients ➕</div>', unsafe_allow_html=True)
    extra_qty = {}
    cols = st.columns(4)
    for i, (name, price) in enumerate(EXTRAS.items()):
        with cols[i % 4]:
            extra_qty[name] = st.number_input(f"{name}\nRs {price}", 0, 20, 0, key=f"e_{name}")

    notes = st.text_area("📝 Khaas Hidayat (optional)", placeholder="Misal: aloo kam, mirch tez...")

# ------------------------------------------------------------------
# PRICE CALCULATION
# ------------------------------------------------------------------
per_person = BASE_PER_PERSON + RICE[rice] + PROTEIN[protein] + STYLE[style]
degh_price = per_person * persons
flavour_price = FLAVOUR[flavour]
sides_price = sum(SIDES[k] * q for k, q in side_qty.items())
extras_price = sum(EXTRAS[k] * q for k, q in extra_qty.items())
total = degh_price + flavour_price + sides_price + extras_price

lines = [
    f"*{STORE_NAME} - Order*",
    f"Naam: {cust_name or '-'}",
    f"Phone: {cust_phone or '-'}",
    f"Address: {cust_addr or '-'}",
    f"Delivery Date: {cust_date}",
    "",
    f"Degh: {size_name}",
    f"Rice: {rice}",
    f"Protein: {protein}",
    f"Style: {style}",
    f"Essence: {flavour}",
    f"Mirch: {spice}",
]
chosen_sides = [f"{k} x{q}" for k, q in side_qty.items() if q]
chosen_extras = [f"{k} x{q}" for k, q in extra_qty.items() if q]
lines.append("Side Ons: " + (", ".join(chosen_sides) or "Koi nahi"))
lines.append("Extras: " + (", ".join(chosen_extras) or "Koi nahi"))
if notes:
    lines.append(f"Hidayat: {notes}")
lines += ["", f"Degh Price: Rs {degh_price:,}", f"Essence: Rs {flavour_price:,}",
          f"Side Ons: Rs {sides_price:,}", f"Extras: Rs {extras_price:,}",
          f"*TOTAL: Rs {total:,}*"]
order_text = "\n".join(lines)

# ------------------------------------------------------------------
# TAB 2: summary
# ------------------------------------------------------------------
with tab2:
    st.markdown('<div class="section-title">Aap ka Order</div>', unsafe_allow_html=True)
    st.code(order_text, language=None)
    st.markdown(f'<div class="total-box">Total: Rs {total:,}</div>', unsafe_allow_html=True)
    st.write("")
    b1, b2 = st.columns(2)
    with b1:
        st.download_button("⬇️ Order Download Karein", order_text,
                           file_name="liza_biryani_order.txt")
    with b2:
        st.link_button("📲 WhatsApp par Order Bhejein",
                       f"https://wa.me/{WHATSAPP_NUMBER}?text={quote(order_text)}")

# ------------------------------------------------------------------
# TAB 3: Groq AI
# ------------------------------------------------------------------
def get_groq_key():
    try:
        return st.secrets["GROQ_API_KEY"]
    except Exception:
        return os.environ.get("GROQ_API_KEY")


def ask_groq(prompt):
    key = get_groq_key()
    if not key:
        return "⚠️ GROQ_API_KEY set nahi hai. Streamlit Secrets mein key add karein."
    try:
        client = Groq(api_key=key)
        res = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system",
                 "content": "You are a friendly Pakistani biryani chef and food copywriter."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.8,
        )
        return res.choices[0].message.content
    except Exception as e:
        return f"❌ Groq error: {e}"


with tab3:
    st.markdown('<div class="section-title">AI Chef 👨‍🍳</div>', unsafe_allow_html=True)
    st.write("Aap ke chune hue biryani ke baare mein AI se content banwayein.")
    kind = st.selectbox("Kya chahiye?", [
        "Mazedar description (menu ke liye)",
        "Pakka-ne ke khaas tips",
        "Social media post / caption",
        "Is biryani ke saath kya khayein (pairing)",
    ])
    lang = st.radio("Zaban", ["Roman Urdu", "English", "Urdu"], horizontal=True)

    if st.button("✨ Content Banayein"):
        extras_txt = ", ".join(chosen_extras + chosen_sides) or "none"
        prompt = (
            f"Biryani details: {style} with {protein}, {rice} rice, {flavour} essence, "
            f"spice level {spice}, degh for {persons} people, extras/sides: {extras_txt}. "
            f"Store name: {STORE_NAME}. Task: {kind}. Language: {lang}. "
            "Keep it short, warm and Pakistani in style."
        )
        with st.spinner("Chef soch raha hai..."):
            st.markdown(ask_groq(prompt))

st.markdown("---")
st.caption(f"🍛 {STORE_NAME} • Made with ❤️ in Pakistan")
