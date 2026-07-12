import os
import smtplib
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

# 🟢 FORCE ABSOLUTE PATH RESOLUTION TO ROOT PROJECT DIRECTORY
# This explicitly climbs out of app/services/ back to the root level workspace folder
root_dir = Path(__file__).resolve().parent.parent.parent
env_path = root_dir / '.env'
load_dotenv(dotenv_path=env_path)

try:
    from app.services.email import EmailAgent
except ImportError:
    from app.agent.email_agent import EmailAgent

def send_digest_email(dashboard_content: str, field: str = "AI/ML Engineer") -> dict:
    """
    Takes the structured markdown dashboard, formats it to premium HTML cards,
    and dispatches it to your configured inbox.
    """
    user_profile = {
        "name": "Syed Aafreen"
    }
    
    agent = EmailAgent(user_profile=user_profile)
    dashboard_payload = agent.create_dashboard_response(dashboard_markdown=dashboard_content, field=field)
    html_content = dashboard_payload.to_html()
    
    # Extract keys and strip invisible characters/quotes securely
    sender_email = os.getenv("EMAIL_USER")
    sender_password = os.getenv("EMAIL_PASSWORD")
    
    if sender_email:
        sender_email = sender_email.strip().strip("'").strip('"')
    if sender_password:
        sender_password = sender_password.strip().strip("'").strip('"')
        
    recipient_email = sender_email
    
    # Log validation metrics immediately to debug trace console if missing
    if not sender_email or not sender_password:
        return {
            "success": False,
            "error": f"Missing credentials. Looked in: {env_path}. User found: {'YES' if sender_email else 'NO'}, Pass found: {'YES' if sender_password else 'NO'}"
        }
        
    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"🚀 Your Daily {field} Career Dashboard"
    msg["From"] = f"Career Pipeline Agent <{sender_email}>"
    msg["To"] = recipient_email
    
    msg.attach(MIMEText(html_content, "html"))
    
    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls() 
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, recipient_email, msg.as_string())
            
        return {
            "success": True,
            "error": None
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }