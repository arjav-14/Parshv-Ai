import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header
import threading

SMTP_HOST = os.environ.get("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.environ.get("SMTP_PORT", 587))
# Google App Password provided by user (spaces stripped)
SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "ahzqsayjreaohope")
# Gmail sender address
SMTP_USER = os.environ.get("SMTP_USER", "arjavbadjate1709@gmail.com")
ADMIN_NOTIFICATION_EMAIL = os.environ.get("ADMIN_NOTIFICATION_EMAIL", "arjavbadjate1709@gmail.com")


def send_email_async(to_email: str, subject: str, html_body: str, text_body: str = None):
    """Sends an email in a background thread to avoid blocking API latency."""
    def _send():
        if not SMTP_USER or not SMTP_PASSWORD:
            print(f"[mailer] Warning: SMTP_USER not set. Email to {to_email} skipped.")
            return

        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = Header(subject, "utf-8")
            msg["From"] = f"Parshv AI <{SMTP_USER}>"
            msg["To"] = to_email

            if text_body:
                msg.attach(MIMEText(text_body, "plain", "utf-8"))
            msg.attach(MIMEText(html_body, "html", "utf-8"))

            server = smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10)
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.sendmail(SMTP_USER, [to_email], msg.as_string())
            server.quit()
            print(f"[mailer] Successfully sent email to {to_email}")
        except Exception as e:
            print(f"[mailer] Failed to send email to {to_email}: {e}")

    thread = threading.Thread(target=_send, daemon=True)
    thread.start()


def notify_quota_request(name: str, email: str, use_case: str, requested_chars: int, note: str, request_id: str):
    """
    Sends notification email to both:
    1. The applicant (confirmation that request is received and pending admin approval)
    2. The admin (lead alert to review and approve)
    """
    # 1. Confirmation to User (Pending Admin Approval)
    user_subject = f"Parshv AI Beta — Quota Request Received (#{request_id})"
    user_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
    </head>
    <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color: #fafaf9; margin: 0; padding: 24px; color: #09090b;">
        <div style="max-width: 560px; margin: 0 auto; background-color: #ffffff; border: 1px solid #e4e4e7; border-radius: 16px; padding: 32px; box-shadow: 0 4px 12px rgba(0,0,0,0.03);">
            <div style="margin-bottom: 24px;">
                <span style="font-size: 20px; font-weight: 900; color: #09090b;">Parshv<span style="color: #ea580c;">AI</span></span>
                <span style="font-size: 11px; background-color: #ffedd5; color: #9a3412; padding: 2px 8px; border-radius: 9999px; font-weight: bold; margin-left: 8px;">24 kHz Neural Studio</span>
            </div>
            
            <h2 style="font-size: 20px; font-weight: 800; color: #09090b; margin-top: 0; margin-bottom: 12px;">Hello {name},</h2>
            <p style="font-size: 14px; line-height: 1.6; color: #52525b; margin-bottom: 20px;">
                Thank you for applying for extra quota in the <strong>Parshv AI Public Beta</strong>. Your application has been received and is currently <strong>pending review by our administrator</strong>.
            </p>

            <div style="background-color: #f4f4f5; border-radius: 12px; padding: 16px; margin-bottom: 24px; font-size: 13px;">
                <div style="margin-bottom: 8px;"><strong>Application ID:</strong> <span style="font-family: monospace; color: #ea580c;">{request_id}</span></div>
                <div style="margin-bottom: 8px;"><strong>Use Case:</strong> {use_case}</div>
                <div style="margin-bottom: 8px;"><strong>Requested Quota:</strong> {requested_chars:,} characters</div>
                <div><strong>Status:</strong> <span style="color: #d97706; font-weight: bold;">Pending Admin Approval</span></div>
            </div>

            <p style="font-size: 14px; line-height: 1.6; color: #52525b; margin-bottom: 24px;">
                Our team reviews requests regularly. As soon as an administrator approves your application, your requested character quota will be credited directly to your account and you will receive an approval confirmation.
            </p>

            <div style="border-top: 1px solid #e4e4e7; padding-top: 20px; font-size: 12px; color: #a1a1aa; text-align: center;">
                © 2026 Parshv AI · Built for Indian Languages (Hindi, Marathi, English)
            </div>
        </div>
    </body>
    </html>
    """
    send_email_async(email, user_subject, user_html)

    # 2. Alert to Admin
    target_admin = ADMIN_NOTIFICATION_EMAIL or SMTP_USER
    if target_admin:
        admin_subject = f"[Action Required: Quota Request] {name} - {requested_chars:,} chars"
        admin_html = f"""
        <div style="font-family: sans-serif; padding: 20px;">
            <h3>New Quota Request Pending Approval</h3>
            <p><strong>Name:</strong> {name}</p>
            <p><strong>Email:</strong> {email}</p>
            <p><strong>Use Case:</strong> {use_case}</p>
            <p><strong>Requested Characters:</strong> {requested_chars:,}</p>
            <p><strong>Note:</strong> {note or 'None'}</p>
            <p><strong>Application ID:</strong> {request_id}</p>
            <p style="margin-top: 15px; color: #d97706; font-weight: bold;">
                Status: Pending Admin Approval. Log into the Admin panel or call POST /v1/admin/quota-requests/{request_id}/approve to grant credits.
            </p>
        </div>
        """
        send_email_async(target_admin, admin_subject, admin_html)


def notify_quota_approved(name: str, email: str, granted_chars: int, new_total_balance: int):
    """Sends notification to user when their quota has been approved by admin."""
    subject = f"Parshv AI - Your Quota Request of {granted_chars:,} Characters is Approved"
    html_body = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
    </head>
    <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color: #fafaf9; margin: 0; padding: 24px; color: #09090b;">
        <div style="max-width: 560px; margin: 0 auto; background-color: #ffffff; border: 1px solid #e4e4e7; border-radius: 16px; padding: 32px; box-shadow: 0 4px 12px rgba(0,0,0,0.03);">
            <div style="margin-bottom: 24px;">
                <span style="font-size: 20px; font-weight: 900; color: #09090b;">Parshv<span style="color: #ea580c;">AI</span></span>
                <span style="font-size: 11px; background-color: #dcfce7; color: #166534; padding: 2px 8px; border-radius: 9999px; font-weight: bold; margin-left: 8px;">Quota Approved</span>
            </div>
            
            <h2 style="font-size: 20px; font-weight: 800; color: #09090b; margin-top: 0; margin-bottom: 12px;">Hello {name},</h2>
            <p style="font-size: 14px; line-height: 1.6; color: #52525b; margin-bottom: 20px;">
                Great news! Your request for additional character quota has been <strong>approved by the administrator</strong>.
            </p>

            <div style="background-color: #f0fdf4; border: 1px solid #bbf7d0; border-radius: 12px; padding: 20px; margin-bottom: 24px; text-align: center;">
                <span style="font-size: 12px; font-weight: bold; text-transform: uppercase; color: #15803d; letter-spacing: 0.05em;">Approved Allocation</span>
                <div style="font-size: 32px; font-weight: 900; color: #166534; margin: 6px 0;">+{granted_chars:,} Characters</div>
                <div style="font-size: 13px; color: #15803d;">Updated Account Balance: <strong>{new_total_balance:,} characters</strong></div>
            </div>

            <p style="font-size: 14px; line-height: 1.6; color: #52525b; margin-bottom: 24px;">
                You can now continue synthesizing high-definition speech across Hindi, Marathi, and English on the Voice Studio playground or through our REST/Streaming APIs.
            </p>

            <div style="border-top: 1px solid #e4e4e7; padding-top: 20px; font-size: 12px; color: #a1a1aa; text-align: center;">
                © 2026 Parshv AI · Built for Indian Languages
            </div>
        </div>
    </body>
    </html>
    """
    send_email_async(email, subject, html_body)
