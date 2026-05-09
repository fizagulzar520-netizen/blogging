# AI Blog Generator — Setup Guide

## What Was Fixed

| # | Issue | Fix Applied |
|---|-------|-------------|
| 1 | `If1` only checked `http` — not `https://` URLs | Now checks `startsWith("http://") || startsWith("https://")` |
| 2 | `Send: Working on it` had **no outgoing connection** — it was a dead end | Connected: `Input → Send: Working on it → If1` |
| 3 | `Send: Working on it` used `$json.from` (WhatsApp inbound field) | Changed to `$node["Input"].json["whatsapp_number"]` |
| 4 | `Send Blog to WhatsApp` also used `$json.from` | Changed to `$node["Input"].json["whatsapp_number"]` |
| 5 | `Webhook` connected directly to `IF: Valid WhatsApp Message` (disabled node) | Removed that dead branch; `Webhook → Respond to Webhook + Input` |
| 6 | `Respond to Webhook` returned plain `OK` text | Now returns JSON `{status, message, topic, whatsapp}` |
| 7 | Streamlit app had no URL format validation | Added `is_valid_url()` — requires `http://` or `https://` prefix |
| 8 | Streamlit app had no WhatsApp number format check | Added `is_valid_whatsapp()` — E.164 format (+country + digits) |

---

## n8n Cloud Setup (Step-by-Step)

### 1. Import the workflow
1. Go to [https://app.n8n.cloud](https://app.n8n.cloud) and log in
2. Click **+ New Workflow**
3. Click the **⋮ menu → Import from file**
4. Upload `fixed_workflow.json`

### 2. Configure credentials

You need these credentials in n8n (Settings → Credentials):

| Credential | Used By | Notes |
|------------|---------|-------|
| Google Drive OAuth2 | Upload Blog, Make Public | Authorize with your Google account |
| Groq API | Groq Chat Model2, Model3 | Free tier at console.groq.com |
| Mistral API | Mistral Chat Models | platform.mistral.ai |
| Serper API | Serper API node | serper.dev (100 free searches/month) |

### 3. Configure UltraMsg (WhatsApp)
In the **Input** node, update:
- `instance_id` → your UltraMsg instance ID (e.g. `instance173720`)
- `token` → your UltraMsg API token

Get these from [ultramsg.com](https://ultramsg.com) after creating an instance and scanning the QR code with WhatsApp.

### 4. Activate & get webhook URL
1. Click **Save**, then toggle **Active** (top right)
2. Click the **Webhook** node → copy the **Production URL**
3. It will look like: `https://yourname.app.n8n.cloud/webhook/blog-generator`

> ⚠️ Always use the **Production URL**, not the Test URL. The Test URL only works when you're in the editor with "Listen for test event" active.

### 5. Run the Streamlit app
```bash
pip install -r requirements.txt
streamlit run blog_generator_app.py
```

Paste your Production webhook URL and WhatsApp number (e.g. `+923001234567`) into the Configuration section.

---

## Workflow Flow (Fixed)

```
Webhook (POST /webhook/blog-generator)
  ├── Respond to Webhook  ← immediately returns JSON to Streamlit
  └── Input (extract topic, whatsapp_number, tone, etc.)
        └── Send: Working on it  ← sends "⏳ Generating..." to WhatsApp
              └── If1 (does topic start with http:// or https://)
                    ├── YES → HTTP Request (fetch URL content) → Business Analyst
                    └── NO  → Name Path → Business Analyst
                                └── ... (SEO, Keywords, Outline, Write, Humanize)
                                      └── Code JS 15 → Google Drive: Upload
                                            └── Google Drive: Make Public
                                                  └── Send Blog to WhatsApp ✅
```

---

## Troubleshooting

**Workflow not triggering?**
- Make sure the workflow is **Active** (toggle in top-right)
- Use the Production URL, not the test URL

**WhatsApp not receiving messages?**
- Confirm UltraMsg instance is connected (green dot in dashboard)
- WhatsApp must have been recently active on the linked device
- Number format must be `+[country code][number]` with no spaces or dashes

**Google Drive errors?**
- Re-authorize Google Drive credentials in n8n Settings → Credentials
- Ensure the Google account has Drive access

**Groq/Mistral errors?**
- Check API key validity at their respective dashboards
- Groq free tier: 14,400 req/day; Mistral free tier has rate limits

**Blog generation very slow?**
- Multiple AI agents run sequentially — 2-5 minutes is normal
- Check n8n execution logs for which node is stuck
