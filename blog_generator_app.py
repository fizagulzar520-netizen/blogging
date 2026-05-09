import streamlit as st
import requests
import json
import re
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="AI Blog Generator",
    page_icon="📝",
    layout="centered"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .stButton>button {
        width: 100%;
        background-color: #25D366;
        color: white;
        font-weight: bold;
        padding: 0.5rem 1rem;
        border-radius: 10px;
    }
    .success-box {
        padding: 1rem;
        border-radius: 10px;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
    }
    .error-box {
        padding: 1rem;
        border-radius: 10px;
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
    }
    </style>
""", unsafe_allow_html=True)

# ── Validation helpers ──────────────────────────────────────────────────────

def is_valid_url(url: str) -> bool:
    """Return True only if url starts with http:// or https://"""
    url = url.strip()
    return url.startswith("http://") or url.startswith("https://")

def is_valid_whatsapp(number: str) -> bool:
    """Basic E.164-style check: + followed by 7-15 digits."""
    return bool(re.match(r'^\+\d{7,15}$', number.strip()))

# ── Session state ───────────────────────────────────────────────────────────

if 'generation_status' not in st.session_state:
    st.session_state.generation_status = None
if 'last_topic' not in st.session_state:
    st.session_state.last_topic = ""

# ── Header ──────────────────────────────────────────────────────────────────

st.markdown('<div class="main-header">📝 AI Blog Generator</div>', unsafe_allow_html=True)
st.markdown("---")

# ── Configuration ────────────────────────────────────────────────────────────

with st.expander("⚙️ Configuration", expanded=True):
    st.markdown("### Workflow Settings")

    n8n_webhook_url = st.text_input(
        "n8n Webhook URL",
        value="https://blogging.app.n8n.cloud/webhook/blog-generator",
        help="Production webhook URL from your n8n cloud workflow (must start with https://)"
    )

    # Live URL validation feedback
    if n8n_webhook_url.strip() and n8n_webhook_url.strip() != "https://your-n8n-instance.app.n8n.cloud/webhook/blog-generator":
        if is_valid_url(n8n_webhook_url):
            st.success("✅ Webhook URL looks valid")
        else:
            st.error("❌ URL must start with http:// or https://")

    whatsapp_number = st.text_input(
        "WhatsApp Number (with country code)",
        value="+923001234567",
        help="Include country code, e.g. +923001234567 for Pakistan"
    )

    if whatsapp_number.strip() and whatsapp_number.strip() != "+923001234567":
        if is_valid_whatsapp(whatsapp_number):
            st.success("✅ WhatsApp number format looks valid")
        else:
            st.warning("⚠️ Number should start with + and contain 7-15 digits (e.g. +923001234567)")

    st.markdown("### Optional Settings")
    word_count = st.slider("Approximate word count", 500, 3000, 1500, 100)

# ── Main inputs ──────────────────────────────────────────────────────────────

st.markdown("### 📋 Blog Topic")
blog_topic = st.text_area(
    "Enter your blog topic or idea",
    placeholder="Example: The future of artificial intelligence in healthcare\nor: How to start a successful e-commerce business in 2025",
    height=120,
    help="Be as specific as possible for better results"
)

st.markdown("### 🎯 Target Audience (Optional)")
target_audience = st.text_input(
    "Who is this blog for?",
    placeholder="Example: Small business owners, Tech enthusiasts, Healthcare professionals"
)

st.markdown("### 🎨 Writing Tone")
tone = st.selectbox(
    "Select the tone of the blog",
    ["Professional", "Conversational", "Academic", "Casual", "Persuasive"]
)

st.markdown("---")

# ── Generate button ───────────────────────────────────────────────────────────

col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    generate_button = st.button("🚀 Generate Blog & Send to WhatsApp", type="primary")

# ── Handle generation ─────────────────────────────────────────────────────────

if generate_button:
    errors = []

    if not blog_topic.strip():
        errors.append("⚠️ Please enter a blog topic.")

    webhook_url = n8n_webhook_url.strip()
    if not webhook_url or webhook_url == "https://your-n8n-instance.app.n8n.cloud/webhook/blog-generator":
        errors.append("⚠️ Please set your n8n webhook URL in Configuration.")
    elif not is_valid_url(webhook_url):
        errors.append("❌ Webhook URL must start with http:// or https://")

    wa_number = whatsapp_number.strip()
    if not wa_number or wa_number == "+923001234567":
        errors.append("⚠️ Please enter your actual WhatsApp number in Configuration.")
    elif not is_valid_whatsapp(wa_number):
        errors.append("❌ WhatsApp number must start with + followed by 7-15 digits (e.g. +923001234567)")

    if errors:
        for err in errors:
            st.error(err)
    else:
        with st.spinner("🔄 Generating your blog… This may take 2-5 minutes."):
            try:
                payload = {
                    "topic": blog_topic.strip(),
                    "whatsapp_number": wa_number,
                    "target_audience": target_audience.strip() if target_audience else "",
                    "tone": tone,
                    "word_count": word_count,
                    "timestamp": datetime.now().isoformat()
                }

                response = requests.post(
                    webhook_url,
                    json=payload,
                    headers={"Content-Type": "application/json"},
                    timeout=300  # 5 minutes
                )

                if response.status_code in [200, 201]:
                    st.session_state.generation_status = "success"
                    st.session_state.last_topic = blog_topic

                    st.success("✅ Blog generation started successfully!")
                    st.markdown(f"""
                    <div class="success-box">
                        <h3>🎉 Success!</h3>
                        <p><strong>Your blog is being generated!</strong></p>
                        <ul>
                            <li>📝 Topic: {blog_topic[:60]}{'…' if len(blog_topic) > 60 else ''}</li>
                            <li>📱 Will be sent to: {wa_number}</li>
                            <li>⏱️ Estimated time: 2-5 minutes</li>
                        </ul>
                        <p><em>You will receive the blog as a document on WhatsApp shortly.</em></p>
                    </div>
                    """, unsafe_allow_html=True)

                    try:
                        response_data = response.json()
                        if response_data:
                            with st.expander("📊 View Response Details"):
                                st.json(response_data)
                    except Exception:
                        pass

                else:
                    st.error(f"❌ Error: HTTP {response.status_code}")
                    st.code(response.text, language="text")

            except requests.exceptions.Timeout:
                st.warning("⏱️ Request timed out — the blog may still be processing. Check WhatsApp in a few minutes.")
            except requests.exceptions.ConnectionError as e:
                st.error(f"🔌 Connection error: {e}\n\nCheck your n8n webhook URL and internet connection.")
            except Exception as e:
                st.error(f"❌ Unexpected error: {e}")

# ── Info section ──────────────────────────────────────────────────────────────

st.markdown("---")
with st.expander("ℹ️ How it works"):
    st.markdown("""
    ### Workflow Process

    1. **Input Collection** — You provide topic, tone, audience, and WhatsApp number
    2. **Acknowledgement** — n8n immediately sends "Working on it" to your WhatsApp
    3. **AI Generation** — The workflow:
       - Analyses the topic via Business Analyst agent
       - Searches competitors and SEO data
       - Generates an outline and writes the full blog
       - Humanizes and formats the content as HTML
    4. **Google Drive Upload** — Blog is saved and made publicly accessible
    5. **WhatsApp Delivery** — Document is sent to your number

    ### n8n Cloud Setup Tips
    - Use the **Production** webhook URL (not the Test URL)
    - Activate the workflow before sending requests
    - Your webhook URL format: `https://<your-subdomain>.app.n8n.cloud/webhook/blog-generator`

    ### Troubleshooting
    - **Not receiving messages?** Verify your WhatsApp number includes the country code
    - **Webhook 404?** Make sure the workflow is **active** in n8n
    - **Slow response?** Complex topics can take up to 5 minutes — be patient
    """)

# ── Footer ─────────────────────────────────────────────────────────────────

st.markdown("---")
st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>Built with Streamlit • Powered by n8n Cloud & AI</p>
    </div>
""", unsafe_allow_html=True)
