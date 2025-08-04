import smtplib
import json
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formataddr
import ssl

def send_email(sender_config, recipient, subject, body):
    """Sends an email using the provided SMTP configuration."""
    try:
        smtp_host = sender_config.get('host')
        smtp_port = sender_config.get('port', 587)
        smtp_username = sender_config.get('username')
        smtp_password = sender_config.get('password')
        smtp_security = sender_config.get('security', 'starttls').lower()

        msg = MIMEMultipart()
        msg['Subject'] = subject
        msg['From'] = formataddr((sender_config.get('sender_name', 'Sender'), smtp_username))
        msg['To'] = recipient
        msg.attach(MIMEText(body, 'plain'))

        if smtp_security == 'ssl':
            # Connect using SMTP_SSL (port 465)
            with smtplib.SMTP_SSL(smtp_host, smtp_port, context=ssl.create_default_context()) as server:
                server.login(smtp_username, smtp_password)
                server.send_message(msg)

        elif smtp_security in ['starttls', 'tls']:
            # Connect and upgrade to TLS (port 587 or 25)
            with smtplib.SMTP(smtp_host, smtp_port) as server:
                server.ehlo()
                server.starttls()
                server.ehlo()
                server.login(smtp_username, smtp_password)
                server.send_message(msg)

        else:
            # No security or other specified protocols
            with smtplib.SMTP(smtp_host, smtp_port) as server:
                server.login(smtp_username, smtp_password)
                server.send_message(msg)

        return True

    except smtplib.SMTPAuthenticationError as e:
        print(f"Authentication error for {smtp_host}: {e}")
        return False
    except smtplib.SMTPException as e:
        print(f"SMTP error for {smtp_host}: {e}")
        return False
    except Exception as e:
        print(f"Unexpected error for {smtp_host}: {e}")
        return False

def main():
    # Load SMTP configurations
    try:
        with open('data/senders1.json', 'r', encoding='utf-8') as f:
            senders_config = json.load(f)
    except FileNotFoundError:
        print("Error: senders1.json not found.")
        return
    except json.JSONDecodeError as e:
        print(f"Error decoding JSON: {e}")
        return

    # Load recipients
    try:
        with open('data/recipient.txt', 'r', encoding='utf-8') as f:
            recipients = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print("Error: recipient1.txt not found.")
        return

    if not senders_config:
        print("No SMTP configurations found.")
        return

    subject = "Test Email"
    body = "This is a test email."

    for sender_config in senders_config:
        for recipient in recipients:
            success = send_email(sender_config, recipient, subject, body)
            if success:
                print(f"Email sent to {recipient} using {sender_config.get('host')}")
            else:
                print(f"Failed to send email to {recipient} using {sender_config.get('host')}")

if __name__ == "__main__":
    main()