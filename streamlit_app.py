"""BlipBox - web UI:  streamlit run streamlit_app.py"""
import streamlit as st

import qr_core as qc

st.set_page_config(page_title="BlipBox", page_icon="🔳")
st.title("BlipBox")
st.caption("Turn text and links into QR codes you can download.")

with st.sidebar:
    st.header("Style & options")
    fg = st.color_picker("Foreground", "#000000")
    bg = st.color_picker("Background", "#FFFFFF")
    box = st.slider("Box size", 1, 30, 10)
    border = st.slider("Border", 0, 20, 4)
    ec = st.selectbox("Error correction", list(qc.ERROR_LEVELS), index=1)
    logo = st.file_uploader("Center logo (optional)", type=["png", "jpg", "jpeg"])
    if logo:
        st.caption("Logo added: error correction forced to H.")

opts = dict(fill_color=fg, back_color=bg, box_size=box, border=border,
            error_correction=ec, logo=logo)

tabs = st.tabs(["Text / URL", "Wi-Fi", "Email", "Phone", "Contact", "Batch"])
payload = None

with tabs[0]:
    t = st.text_area("Text or URL", key="t")
    if st.button("Generate", key="g0"):
        payload = ("text", t)
with tabs[1]:
    ssid = st.text_input("SSID")
    pw = st.text_input("Password", type="password")
    sec = st.selectbox("Security", ["WPA", "WEP", "nopass"])
    hid = st.checkbox("Hidden network")
    if st.button("Generate", key="g1"):
        payload = ("wifi", (ssid, pw, sec, hid))
with tabs[2]:
    to = st.text_input("To")
    sub = st.text_input("Subject")
    body = st.text_area("Body", key="body")
    if st.button("Generate", key="g2"):
        payload = ("email", (to, sub, body))
with tabs[3]:
    num = st.text_input("Phone number")
    if st.button("Generate", key="g3"):
        payload = ("phone", num)
with tabs[4]:
    name = st.text_input("Name")
    cph = st.text_input("Phone", key="cph")
    cem = st.text_input("Email", key="cem")
    org = st.text_input("Organization")
    url = st.text_input("Website")
    if st.button("Generate", key="g4"):
        payload = ("contact", (name, cph, cem, org, url))

if payload:
    kind, val = payload
    try:
        text = {
            "text": lambda: qc.normalize_url(val),
            "wifi": lambda: qc.wifi_payload(*val),
            "email": lambda: qc.email_payload(*val),
            "phone": lambda: qc.phone_payload(val),
            "contact": lambda: qc.vcard_payload(*val),
        }[kind]()
        img = qc.generate_qr(text, **opts)
        st.image(img, caption="Preview")
        st.download_button("Download PNG", qc.to_png_bytes(img), "qrcode.png", "image/png")
    except qc.QRInputError as e:
        st.error(str(e))

with tabs[5]:
    batch_text = st.text_area("One entry per line", key="batch")
    up = st.file_uploader("…or upload a .txt file", type=["txt"])
    if st.button("Build ZIP", key="gb"):
        raw = up.read().decode("utf-8", "ignore") if up else batch_text
        try:
            data, ok, errs = qc.batch_to_zip(raw.splitlines(), **opts)
            st.success(f"Generated {ok} QR codes.")
            for e in errs:
                st.warning(e)
            st.download_button("Download ZIP", data, "qrcodes.zip", "application/zip")
        except qc.QRInputError as e:
            st.error(str(e))
