from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from io import BytesIO
import ipaddress
from urllib.parse import urlparse
import streamlit as st
import pandas as pd
from datetime import datetime
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="PhishGuard AI",
    page_icon="🛡️",
    layout="wide",
)

# CYBERSECURITY THEME
st.markdown("""
<style>
.stApp {
    background-color: #0B1120;
    color: #E2E8F0;
}

[data-testid="stSidebar"] {
    background-color: #111C33;
}

h1, h2, h3 {
    color: #38BDF8 !important;
}

.stTextArea textarea {
    background-color: #172554;
    color: white;
    border: 1px solid #38BDF8;
}

.stButton button {
    background-color: #0284C7;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 10px 22px;
}

.stButton button:hover {
    background-color: #0369A1;
    color: white;
}
</style>
""", unsafe_allow_html=True)

# SIDEBAR
st.sidebar.title("🛡️ PhishGuard AI")
st.sidebar.markdown("---")
st.sidebar.write("🏠 Dashboard")
st.sidebar.write("📩 Message Analyzer")
st.sidebar.write("🔗 URL Analyzer")
st.sidebar.write("📊 Analytics")

# ANALYSIS COUNTERS
if "message_count" not in st.session_state:
    st.session_state.message_count = 0

if "url_count" not in st.session_state:
    st.session_state.url_count = 0

if "high_risk_count" not in st.session_state:
    st.session_state.high_risk_count = 0
    if "scan_history" not in st.session_state:
        st.session_state.scan_history = []
    if "medium_risk_count" not in st.session_state:
        st.session_state.medium_risk_count = 0
        if "low_risk_count" not in st.session_state:
            st.session_state.low_risk_count = 0
# MAIN DASHBOARD
st.title("🛡️ PhishGuard AI")
st.subheader("AI-Powered Phishing Detection System")
st.markdown("### 📊 Security Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Messages Analyzed", st.session_state.message_count)

with col2:
    st.metric("URLs Analyzed", st.session_state.url_count)

with col3:
    st.metric("High Risk Alerts", st.session_state.high_risk_count)

st.markdown("---")

# MESSAGE ANALYZER
st.header("📩 Message Analyzer")

message = st.text_area(
    "Enter a suspicious message:",
    placeholder="Paste your message here...",
)

if st.button("🔍 Analyze Message"):
    st.session_state.scan_history.append({
    "Type": "Message",
    "Time": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
    "Input": message[:50]
})
    if message.strip():
        st.session_state.message_count += 1
        suspicious_words = [
            "urgent",
            "verify",
            "password",
            "otp",
            "blocked",
            "winner",
            "prize",
            "click here",
            "claim",
            "bank details",
        ]

        detected_words = [
            word for word in suspicious_words
            if word in message.lower()
        ]
        risk_score = len(detected_words)
        max_score = len(suspicious_words)
        risk_percentage = int((risk_score / max_score) * 100)

        st.metric("Risk Score", f"{risk_percentage}%")

        if risk_score >= 4:
            st.session_state.high_risk_count += 1
            st.error("🚨 HIGH RISK - Suspicious Message")
        elif risk_score >= 2:
            st.session_state.medium_risk_count += 1
            st.warning("⚠️ MEDIUM RISK - Be Careful")
        else:
            st.success("✅ LOW RISK - No common warning signs detected")
            st.session_state.low_risk_count += 1

        if detected_words:
            st.subheader("🔎 Warning Signs Detected")
            st.write("Warning signs:", ", ".join(detected_words))
            st.subheader("🛡️ Safety Recommendation")
            st.info(
                "Do not click suspicious links. "
                "Never share your password or OTP. "
                "Verify the message through the official website."
            )
        else:
            st.info("No common suspicious keywords detected.")
    else:
        st.warning("Please enter a message.")

st.markdown("---")

# URL ANALYZER
st.header("🔗 URL Analyzer")

url = st.text_input(
    "Enter a URL to analyze:",
    placeholder="https://example.com",
)

if st.button("🔍 Analyze URL", key="url_analyzer"):
    st.session_state.scan_history.append({
    "Type": "URL",
    "Time": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
    "Input": url[:50]
})
    if url.strip():
        parsed_url = urlparse(url.strip())

        if parsed_url.scheme in ["http", "https"] and parsed_url.netloc:
            st.success("✅ Valid URL format")
            st.session_state.url_count += 1

            hostname = parsed_url.hostname

            try:
                ipaddress.ip_address(hostname)
                st.warning("⚠️ IP address detected in URL!")
            except ValueError:
                st.info("No IP address detected.")

            suspicious_words = [
                "login", "verify", "update", "secure", "account", "bank"
            ]
            detected_words = [
                word for word in suspicious_words
                if word in url.lower()
            ]

            if len(detected_words) >= 2:
                st.error("🚨 HIGH RISK - Multiple warning signs")
                st.session_state.high_risk_count += 1
            elif detected_words:
                st.warning("⚠️ MEDIUM RISK - Be Careful")
                st.session_state.medium_risk_count += 1
            else:
                st.success("LOW RISK - No common warning signs detected")

            if detected_words:
                st.write("Warning signs:", ", ".join(detected_words))
        else:
            st.error("❌ Invalid URL format")
    else:
        st.warning("Please enter a URL.")

st.markdown("---")
st.markdown("---")
st.header("📊 Security Analytics")
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Total Messages", st.session_state.message_count)
with col2:
    st.metric("Total URLs", st.session_state.url_count)
with col3:
    st.metric("High Risk Alerts", st.session_state.high_risk_count)

st.markdown("---")


def generate_pdf_report():
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)

    pdf.setTitle("PhishGuard AI Security Report")

    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawString(50, 800, "PHISHGUARD AI")

    pdf.setFont("Helvetica", 12)
    pdf.drawString(50, 770, "Cybersecurity Scan Report")

    pdf.drawString(50, 720, f"Messages Analyzed: {st.session_state.message_count}")
    pdf.drawString(50, 695, f"URLs Analyzed: {st.session_state.url_count}")
    pdf.drawString(50, 670, f"High Risk Alerts: {st.session_state.high_risk_count}")

    pdf.save()
    buffer.seek(0)

    return buffer


pdf_report = generate_pdf_report()
st.download_button(
    label="📄 Download PDF Report",
    data=pdf_report,
    file_name="PhishGuard_Security_Report.pdf",
    mime="application/pdf",
)
st.markdown("---")
st.header("📄 Security Report")
st.markdown("---")
st.header("🛡️ AI Cyber Safety Assistant")

st.write("Get simple cybersecurity safety guidance.")

question = st.text_input(
    "Ask a Cyber Safety Question:",
    placeholder="Example: How can I identify a phishing message?"
)

if st.button("Get Safety Advice"):
    if question.strip():
        st.info(
            "🛡️ Safety Advice: "
            "Never share your password or OTP. "
            "Avoid unknown links. "
            "Check the sender carefully. "
            "Use official websites to verify suspicious messages."
        )
    else:
        st.warning("Please enter a question.")

pdf_file = generate_pdf_report()

st.download_button(
    label="📥 Download PDF Report",
    data=pdf_file,
    file_name="PhishGuard_Security_Report.pdf",
    mime="application/pdf"
)
st.header("📜 Scan History")

if st.session_state.scan_history:
    st.dataframe(
        st.session_state.scan_history,
        use_container_width=True
    )
    df = pd.DataFrame(st.session_state.scan_history)
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="📥 Download Scan History",
        data=csv,
        file_name="PhishGuard_Scan_History.csv",
        mime="text/csv"
    )
else:
    st.info("No scan history available yet.")
st.caption("PhishGuard AI | Cybersecurity Protection Platform")
st.markdown("---")
st.subheader("📊 Risk Distribution")

risk_labels = ["High Risk", "Medium Risk", "Low Risk"]

risk_values = [
    st.session_state.high_risk_count,
    st.session_state.medium_risk_count,
    st.session_state.low_risk_count
]

if sum(risk_values) > 0:
    fig, ax = plt.subplots()
    ax.pie(
        risk_values,
        labels=risk_labels,
        autopct="%1.1f%%",
        startangle=90
    )
    ax.set_title("Message Risk Distribution")
    st.pyplot(fig)
else:
    st.info("Analyze messages to view risk distribution.")