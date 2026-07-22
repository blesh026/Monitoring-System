import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import httpx
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# System Configurations - .strip() prevents hidden newline/space characters from breaking headers
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com").strip()
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SENDER_EMAIL = os.getenv("SENDER_EMAIL", "").strip()
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD", "").strip()


async def generate_ai_incident_report(
    service_name: str, 
    url: str, 
    alert_type: str, 
    raw_message: str, 
    error_details: str = ""
) -> str:
    """
    Uses Gemini API to enrich raw alerts with problem explanations, 
    troubleshooting strategies, and engineering references.
    """
    if not GEMINI_API_KEY:
        print("⚠️ [AI Notifier] GEMINI_API_KEY missing in environment. Using raw alert format.")
        return raw_message

    prompt = f"""
    You are a Senior Site Reliability Engineer (SRE). An automated monitoring system detected an issue with a service.

    INCIDENT DATA:
    - Service Name: {service_name}
    - URL: {url}
    - Alert Classification: {alert_type}
    - Raw Alert Message: {raw_message}
    - Raw Diagnostics: {error_details}

    Task:
    Write a clear, structured incident response guide for the email alert in plain text/markdown.

    Include the following 4 sections:
    1. 🔍 **What Happened**: Explain the issue in simple, conversational terms.
    2. ⚙️ **Likely Technical Root Causes**: 2-3 most common real-world reasons for this specific failure.
    3. 🛠️ **Immediate Troubleshooting Steps**: 3 actionable steps the developer can take right now to diagnose/fix it.
    4. 📚 **Recommended Reading & Real-World Solutions**: Search terms or concepts for resolving this issue.

    Keep it concise, highly practical, and formatted cleanly for an email.
    """

    # Active production models for API key requests
    models_to_try = [
        "gemini-3.5-flash",
        "gemini-3.6-flash",
        "gemini-3.1-flash-lite"
    ]

    headers = {
        "x-goog-api-key": GEMINI_API_KEY,
        "Content-Type": "application/json"
    }

    payload = {
        "contents": [
            {
                "parts": [{"text": prompt}]
            }
        ]
    }

    async with httpx.AsyncClient(timeout=15.0) as client:
        for model in models_to_try:
            endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
            
            try:
                response = await client.post(
                    endpoint, 
                    json=payload, 
                    headers=headers
                )
                
                if response.status_code == 200:
                    data = response.json()
                    ai_text = data['candidates'][0]['content']['parts'][0]['text']
                    print(f"🤖 [AI Notifier] Successfully enriched alert with Gemini AI ({model}) for {service_name}!")
                    return ai_text
                else:
                    print(f"⚠️ [AI Notifier] Model '{model}' returned HTTP {response.status_code}: {response.text}")
            except Exception as e:
                print(f"❌ [AI Notifier] Failed attempt with '{model}': {e}")

    return raw_message


def send_email(to_email: str, subject: str, body: str) -> bool:
    """Dispatches the final email via SMTP."""
    if not to_email or SENDER_EMAIL in ["", "your-app-email@gmail.com"]:
        print("⚠️ [Notify] Email dispatch skipped (configure SENDER_EMAIL & SENDER_PASSWORD).")
        return False

    try:
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.sendmail(SENDER_EMAIL, to_email, msg.as_string())

        print(f"📧 [Notify] Email dispatched to {to_email}")
        return True
    except Exception as e:
        print(f"❌ [Notify Error] Failed to send email to {to_email}: {e}")
        return False