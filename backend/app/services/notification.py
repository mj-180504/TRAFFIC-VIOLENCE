"""Notification service for SMS, Email, and PDF reports."""
import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from email.mime.base import MIMEBase
from email import encoders
from typing import Optional, List
from datetime import datetime
import json

# Optional SMS imports (Twilio)
try:
    from twilio.rest import Client
    TWILIO_AVAILABLE = True
except ImportError:
    TWILIO_AVAILABLE = False


class NotificationService:
    """Service for sending notifications via Email and SMS."""
    
    def __init__(self):
        # Email configuration
        self.smtp_host = os.getenv('SMTP_HOST', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', '587'))
        self.smtp_user = os.getenv('SMTP_USER', '')
        self.smtp_password = os.getenv('SMTP_PASSWORD', '')
        self.from_email = os.getenv('FROM_EMAIL', 'noreply@wrongwaydetector.com')
        
        # Twilio configuration
        self.twilio_sid = os.getenv('TWILIO_SID', '')
        self.twilio_token = os.getenv('TWILIO_TOKEN', '')
        self.twilio_phone = os.getenv('TWILIO_PHONE', '')
        
        if TWILIO_AVAILABLE and self.twilio_sid:
            self.sms_client = Client(self.twilio_sid, self.twilio_token)
        else:
            self.sms_client = None
    
    def send_email(self, to_email: str, subject: str, body: str, 
                   images: List[str] = None) -> bool:
        """Send email notification."""
        if not self.smtp_user or not self.smtp_password:
            print("Email not configured")
            return False
        
        try:
            msg = MIMEMultipart()
            msg['From'] = self.from_email
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Attach body
            msg.attach(MIMEText(body, 'html'))
            
            # Attach images
            if images:
                for img_path in images:
                    if os.path.exists(img_path):
                        with open(img_path, 'rb') as f:
                            part = MIMEBase('application', 'octet-stream')
                            part.set_payload(f.read())
                        encoders.encode_base64(part)
                        part.add_header(
                            'Content-Disposition',
                            f'attachment; filename= {os.path.basename(img_path)}'
                        )
                        msg.attach(part)
            
            # Send email
            server = smtplib.SMTP(self.smtp_host, self.smtp_port)
            server.starttls()
            server.login(self.smtp_user, self.smtp_password)
            server.send_message(msg)
            server.quit()
            
            return True
        except Exception as e:
            print(f"Email send error: {e}")
            return False
    
    def send_sms(self, to_phone: str, message: str) -> bool:
        """Send SMS notification."""
        if not self.sms_client or not self.twilio_phone:
            print("SMS not configured")
            return False
        
        try:
            self.sms_client.messages.create(
                body=message,
                from_=self.twilio_phone,
                to=to_phone
            )
            return True
        except Exception as e:
            print(f"SMS send error: {e}")
            return False
    
    def notify_violation(self, violation_data: dict, recipients: dict):
        """Send violation notification to configured channels."""
        # Build message
        message = f"🚨 Wrong-Way Violation Alert\n\n"
        message += f"Vehicle: {violation_data.get('vehicle_class', 'Unknown')}\n"
        message += f"Time: {violation_data.get('timestamp', 'N/A')}\n"
        message += f"Location: {violation_data.get('location', 'N/A')}\n"
        
        if violation_data.get('plate_number'):
            message += f"Plate: {violation_data['plate_number']}\n"
        
        # Send to phone
        if recipients.get('phone'):
            self.send_sms(recipients['phone'], message)
        
        # Send email with details
        if recipients.get('email'):
            html_body = f"""
            <html>
            <body>
                <h2>🚨 Wrong-Way Violation Alert</h2>
                <table style="border-collapse: collapse;">
                    <tr><td style="padding: 8px;"><strong>Vehicle:</strong></td><td style="padding: 8px;">{violation_data.get('vehicle_class', 'Unknown')}</td></tr>
                    <tr><td style="padding: 8px;"><strong>Time:</strong></td><td style="padding: 8px;">{violation_data.get('timestamp', 'N/A')}</td></tr>
                    <tr><td style="padding: 8px;"><strong>Location:</strong></td><td style="padding: 8px;">{violation_data.get('location', 'N/A')}</td></tr>
                    <tr><td style="padding: 8px;"><strong>Plate:</strong></td><td style="padding: 8px;">{violation_data.get('plate_number', 'N/A')}</td></tr>
                </table>
            </body>
            </html>
            """
            self.send_email(
                recipients['email'],
                "🚨 Wrong-Way Violation Alert",
                html_body,
                violation_data.get('evidence_images', [])
            )


class ReportGenerator:
    """Generate PDF reports for violations."""
    
    @staticmethod
    def generate_violation_report(violation_data: dict, output_path: str) -> str:
        """Generate PDF report for a violation."""
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
            from reportlab.lib.units import inch
            
            doc = SimpleDocTemplate(output_path, pagesize=letter)
            story = []
            styles = getSampleStyleSheet()
            
            # Title
            title = Paragraph("<b>Wrong-Way Driving Violation Report</b>", styles['Title'])
            story.append(title)
            story.append(Spacer(1, 0.3 * inch))
            
            # Details
            details = [
                f"<b>Violation ID:</b> {violation_data.get('id', 'N/A')}",
                f"<b>Date:</b> {violation_data.get('created_at', 'N/A')}",
                f"<b>Vehicle Type:</b> {violation_data.get('vehicle_class', 'Unknown')}",
                f"<b>Confidence:</b> {float(violation_data.get('confidence', 0)) * 100:.1f}%",
                f"<b>Number Plate:</b> {violation_data.get('plate_number', 'Not detected')}",
                f"<b>Location:</b> {violation_data.get('location', 'N/A')}",
                f"<b>Status:</b> {violation_data.get('status', 'Pending')}",
            ]
            
            for detail in details:
                story.append(Paragraph(detail, styles['Normal']))
                story.append(Spacer(1, 0.1 * inch))
            
            # Add evidence image if exists
            if violation_data.get('evidence_image'):
                img_path = violation_data['evidence_image']
                if os.path.exists(img_path):
                    img = Image(img_path, width=4*inch, height=3*inch)
                    story.append(Spacer(1, 0.3 * inch))
                    story.append(Paragraph("<b>Evidence:</b>", styles['Normal']))
                    story.append(Spacer(1, 0.1 * inch))
                    story.append(img)
            
            # Build PDF
            doc.build(story)
            return output_path
            
        except ImportError:
            print("reportlab not installed, skipping PDF generation")
            return ""
        except Exception as e:
            print(f"PDF generation error: {e}")
            return ""


# Singleton instance
_notification_service = None


def get_notification_service() -> NotificationService:
    """Get singleton notification service."""
    global _notification_service
    if _notification_service is None:
        _notification_service = NotificationService()
    return _notification_service
