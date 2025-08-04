import smtplib
import json
import random
import string
import time
import os
import base64
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formataddr, make_msgid
import ssl

def send_email(sender_config, recipient, subject, body):
    """Sends an email using the provided SMTP configuration."""

    try:
        # Extract necessary sender information from the config
        smtp_host = sender_config.get('host')
        smtp_port = sender_config.get('port', 587)  # Default to port 587
        smtp_username = sender_config.get('username')
        smtp_password = sender_config.get('password')
        smtp_security = sender_config.get('security', 'starttls')  # Default to starttls

        msg = MIMEMultipart()
        msg['Subject'] = subject
        msg['From'] = formataddr((sender_config.get('sender_name', 'Sender Name'), smtp_username))  # Use sender_name if available, otherwise a default
        msg['To'] = recipient

        msg.attach(MIMEText(body, 'plain'))  # Use 'plain' for plain text

        # Establish secure connection using appropriate method
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL(smtp_host, smtp_port, context=context) as server:
            if smtp_security == 'ssl':
              server.ehlo()
              server.starttls()
            server.login(smtp_username, smtp_password)
            server.send_message(msg)
        return True  # Indicate success
    except smtplib.SMTPAuthenticationError as e:
        print(f"Authentication error: {e}")
        return False
    except smtplib.SMTPException as e:
        print(f"Error sending email: {e}")
        return False
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return False


def main():
    # Load senders with multiple SMTP configurations
    try:
        with open('data/senders1.json', 'r', encoding='utf-8') as f:
            senders_config = json.load(f)
    except FileNotFoundError:
        print("Error: senders.json not found.")
        return
    except json.JSONDecodeError as e:
        print(f"Error decoding JSON: {e}")
        return

    # Load recipient list
    try:
        with open('data/recipient1.txt', 'r', encoding='utf-8') as f:
            recipients = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print("Error: recipient.txt not found.")
        return

    if not senders_config:
        print("No SMTP configurations found in senders.json")
        return


    # Example usage (customize subject and body):
    subject = "Test Email"
    body = "This is a test email."


    for sender_config in senders_config:
      for recipient in recipients:
          success = send_email(sender_config, recipient, subject, body)
          if success:
              print(f"Email sent to {recipient} using {sender_config.get('host', 'Unknown')}")
          else:
              print(f"Failed to send email to {recipient}")
              


if __name__ == "__main__":
    main()