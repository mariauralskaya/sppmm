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

# Load senders with multiple SMTP configurations
with open('data/senders.json', 'r', encoding='utf-8') as f:
    senders = json.load(f)

# Load recipient list
with open('data/recipient1.txt', 'r', encoding='utf-8') as f:
    recipients = [line.strip() for line in f if line.strip()]

html_folder = 'html_folder'

# List of Chinese subject lines for variation
subject_list = [
    "专属优惠等着你！",
    "别错过我们的最新优惠",
    "为你定制的折扣",
    "来自我们团队的特别公告",
    "你好！这里有一些内容"
]

def generate_dynamic_id(length=12):
    # Generate a random dynamic ID
    chars = string.ascii_letters + string.digits + "!@#$%^&*()_+-="
    return ''.join(random.choice(chars) for _ in range(length))

def get_random_html():
    # Select a random HTML template from folder
    files = [f for f in os.listdir(html_folder) if f.endswith('.html')]
    if not files:
        raise Exception("No HTML files found in html_folder")
    selected_file = random.choice(files)
    with open(os.path.join(html_folder, selected_file), 'r', encoding='utf-8') as f:
        return f.read()

def personalize_html(html_content, dynamic_id):
    # Replace placeholder with dynamic ID
    return html_content.replace('{{DYNAMIC_ID}}', dynamic_id)

def get_dynamic_subject():
    # Pick a random subject line
    return random.choice(subject_list)

# Define multiple SMTP server configurations
smtp_servers = [
    {'host': 'smtp.gmail.com', 'port': 587},
  


   
    # Add more SMTP configurations as needed
]


def create_email(sender_name, sender_email, recipient_email, html_content, subject):
    # Create email message with headers optimized for Chinese inbox
    msg = MIMEMultipart('alternative')
    msg['Subject'] = subject
    msg['From'] = formataddr((sender_name, sender_email))
    msg['To'] = recipient_email
    msg['Message-ID'] = make_msgid()
    msg['MIME-Version'] = '1.0'
    msg['Content-Type'] = 'text/html; charset=utf-8'
    msg['Content-Language'] = 'zh'
    msg['X-Mailer'] = 'DeepAI Sender v1.0'
    msg['Precedence'] = 'bulk'
    msg['List-Unsubscribe'] = '<mailto:unsubscribe@yourdomain.com>'
    msg['Reply-To'] = sender_email
    # Optional: add IP info or other headers
    msg['X-Originating-IP'] = '127.0.0.1'  # Replace with actual IP if known

    # Plain text fallback in Chinese
    text_content = "这封邮件包含HTML内容，请使用支持HTML的邮件客户端查看。"
    part1 = MIMEText(text_content, 'plain', 'utf-8')
    part2 = MIMEText(html_content, 'html', 'utf-8')
    msg.attach(part1)
    msg.attach(part2)

    return msg

def send_email(smtp_config, sender_name, sender_email, sender_password, recipient_email, message):
    # Send email via SMTP server
    try:
        with smtplib.SMTP(smtp_config['host'], smtp_config['port']) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, recipient_email, message.as_string())
        print(f"Successfully sent from {sender_email} ({smtp_config['host']}) to {recipient_email}")
        return True
    except Exception as e:
        print(f"Failed to send from {sender_email} ({smtp_config['host']}) to {recipient_email}: {e}")
        return False

recipients_queue = recipients.copy()

while recipients_queue:
    for sender in senders:
        if not recipients_queue:
            break
        recipient = recipients_queue.pop(0)
        # Randomly select SMTP server for each email
        smtp_config = random.choice(smtp_servers)

        # Prepare personalized HTML with placeholders
        html_template = get_random_html()

        # Generate dynamic ID
        dynamic_id = generate_dynamic_id()

        # Encode the recipient email in base64 and insert into HTML
        recipient_email_b64 = base64.b64encode(recipient.encode('utf-8')).decode('utf-8')
        # Assuming your HTML template has a placeholder like {{RECIPIENT_EMAIL_BASE64}}
        personalized_html = html_template.replace('{{RECIPIENT_EMAIL}}', recipient)
        personalized_html = personalized_html.replace('{{RECIPIENT_EMAIL_BASE64}}', recipient_email_b64)
        # Insert dynamic ID
        personalized_html = personalize_html(personalized_html, dynamic_id)

        # Generate dynamic subject
        subject = get_dynamic_subject()

        # Create email message
        sender_name = sender.get('name', 'Marketing Team')  # Optional display name
        email_msg = create_email(sender_name, sender['email'], recipient, personalized_html, subject)

        # Send the email
        send_email(
            smtp_config,
            sender_name,
            sender['email'],
            sender['password'],
            recipient,
            email_msg
        )

        # Wait randomly between 5-10 seconds to mimic human behavior
        time.sleep(random.uniform(5, 10))
    # Wait 3 minutes after each batch
    if recipients_queue:
        print("Waiting 3 minutes before next batch...")
        time.sleep(180)

print("All emails have been sent.")