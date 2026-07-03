import matplotlib.pyplot as plt
import streamlit as st
import google.generativeai as genai
import os
from dotenv import load_dotenv

from PIL import Image
import fitz
import io

# -------------------------
# Load Gemini API Key
# -------------------------
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("❌ Gemini API Key not found. Check your .env file.")
    st.stop()

genai.configure(api_key=api_key)

model = genai.GenerativeModel("gemini-2.5-flash")

# -------------------------
# Streamlit Page
# -------------------------
st.set_page_config(
    page_title="SmartBill AI",
    page_icon="💡",
    layout="wide"
)

st.title("💡 SmartBill AI")
st.subheader("🤖 AI Powered Electricity Bill Analyzer")

# -------------------------
# Sidebar
# -------------------------
st.sidebar.title("⚡ SmartBill AI")

st.sidebar.markdown("""
### Features
✅ Upload Bill (PDF/Image)

✅ AI Bill Analysis

✅ Energy Saving Tips

✅ Bill Prediction

✅ Download Report
""")

st.sidebar.info("Summer Internship Project")

st.write("Upload your electricity bill and let AI analyze it.")

uploaded_file = st.file_uploader(
    "📄 Upload Electricity Bill",
    type=["pdf", "png", "jpg", "jpeg"]
)

bill_image = None

if uploaded_file:

    st.success(f"✅ Uploaded: {uploaded_file.name}")

    if uploaded_file.type == "application/pdf":
        pdf = fitz.open(stream=uploaded_file.read(), filetype="pdf")
        page = pdf.load_page(0)
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
        image_bytes = pix.tobytes("png")
        bill_image = Image.open(io.BytesIO(image_bytes))
    else:
        bill_image = Image.open(uploaded_file)

    st.image(
        bill_image,
        caption="Uploaded Bill",
        use_container_width=True
    )

    # Analyze Button
    if st.button("🤖 Analyze Bill"):

        with st.spinner("Gemini AI is analyzing your bill..."):

            prompt = """
You are an expert APEPDCL Electricity Bill Analyzer.

Analyze this electricity bill and provide:

1. Consumer Name
2. Service Number
3. Bill Number
4. Units Consumed
5. Total Bill Amount
6. Due Date
7. Bill Summary
8. Energy Saving Tips
9. Estimated Next Month Bill

Display the answer in a neat format.
"""

            response = model.generate_content([prompt, bill_image])

            st.success("✅ Analysis Complete")

            st.markdown("## 📊 AI Analysis")

            st.write(response.text)

st.divider()

st.subheader("📈 Bill Comparison")

previous_bill = st.number_input(
    "Previous Month Bill (₹)",
    min_value=0.0,
    value=1200.0
)

current_bill = st.number_input(
    "Current Month Bill (₹)",
    min_value=0.0,
    value=1500.0
)

if current_bill > 0:

    fig, ax = plt.subplots(figsize=(5,4))

    months = ["Previous", "Current"]
    bills = [previous_bill, current_bill]

    ax.bar(months, bills)

    ax.set_ylabel("Amount (₹)")
    ax.set_title("Electricity Bill Comparison")

    st.pyplot(fig)

    difference = current_bill - previous_bill

    if difference > 0:
        st.warning(f"⚠️ Your bill increased by ₹{difference:.2f}")
    elif difference < 0:
        st.success(f"🎉 Your bill decreased by ₹{abs(difference):.2f}")
    else:
        st.info("No change in bill.")