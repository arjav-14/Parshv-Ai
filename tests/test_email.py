import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

SMTP_HOST = 'smtp.gmail.com'
SMTP_PORT = 587
SMTP_USER = 'arjavbadjate1709@gmail.com'
SMTP_PASSWORD = 'ahzqsayjreaohope'

print(f"Testing Gmail SMTP connection to {SMTP_HOST}:{SMTP_PORT} with {SMTP_USER}...")
try:
    server = smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=15)
    server.ehlo()
    server.starttls()
    server.ehlo()
    server.login(SMTP_USER, SMTP_PASSWORD)
    print("SUCCESS: SMTP Authentication succeeded!")
    
    # Send test message to arjavbadjate1709@gmail.com
    msg = MIMEMultipart('alternative')
    msg['Subject'] = 'Parshv AI — Email Dispatcher Connected'
    msg['From'] = f"Parshv AI <{SMTP_USER}>"
    msg['To'] = SMTP_USER
    
    html = """
    <div style="font-family: sans-serif; padding: 20px; background-color: #fafaf9; border-radius: 12px; border: 1px solid #e4e4e7;">
        <h2 style="color: #09090b; margin-top: 0;">Parshv <span style="color: #ea580c;">AI</span> Email System Verified</h2>
        <p style="color: #52525b;">Your Google App Password has been successfully authenticated with Parshv AI Speech Engine.</p>
        <p style="color: #16a34a; font-weight: bold;">✔ Beta quota request notifications and admin approvals are live.</p>
    </div>
    """
    msg.attach(MIMEText(html, 'html', 'utf-8'))
    server.sendmail(SMTP_USER, [SMTP_USER], msg.as_string())
    server.quit()
    print(f"SUCCESS: Test verification email sent to {SMTP_USER}!")
except Exception as e:
    print(f"ERROR: {e}")
