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
from colorama import init, Fore, Style

# Initialize colorama
init(autoreset=True)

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
    """Generate a random dynamic ID"""
    chars = string.ascii_letters + string.digits + "!@#$%^&*()_+-="
    return ''.join(random.choice(chars) for _ in range(length))

def get_random_html():
    """Select a random HTML template from folder"""
    files = [f for f in os.listdir(html_folder) if f.endswith('.html')]
    if not files:
        raise Exception("No HTML files found in html_folder")
    selected_file = random.choice(files)
    with open(os.path.join(html_folder, selected_file), 'r', encoding='utf-8') as f:
        return f.read()

def personalize_html(html_content, dynamic_id):
    """Replace placeholder with dynamic ID"""
    return html_content.replace('{{DYNAMIC_ID}}', dynamic_id)

def get_dynamic_subject():
    """Pick a random subject line"""
    return random.choice(subject_list)

# SMTP server configurations
smtp_servers = [
    {'host': 'smtp.gmail.com', 'port': 587},
    # Add more SMTP configurations as needed
]

def create_email(sender_name, sender_email, recipient_email, html_content, subject):
    """Create email message with headers optimized for Chinese inbox"""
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
    msg['X-Originating-IP'] = '127.0.0.1'  # Replace with actual IP if known

    # Plain text fallback
    text_content = "这封邮件包含HTML内容，请使用支持HTML的邮件客户端查看。"
    part1 = MIMEText(text_content, 'plain', 'utf-8')
    part2 = MIMEText(html_content, 'html', 'utf-8')
    msg.attach(part1)
    msg.attach(part2)

    return msg

def send_email(smtp_config, sender_name, sender_email, sender_password, recipient_email, message):
    """Send email via SMTP server with colorized output for success/error"""
    try:
        with smtplib.SMTP(smtp_config['host'], smtp_config['port']) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, recipient_email, message.as_string())
        print(Fore.GREEN + f"✅ Success: {sender_email} -> {recipient_email} via {smtp_config['host']}")
        return True
    except Exception as e:
        print(Fore.RED + f"❌ Error: {sender_email} -> {recipient_email} via {smtp_config['host']} | {e}")
        return False

recipients_queue = recipients.copy()

while recipients_queue:
    for sender in senders:
        if not recipients_queue:
            break
        recipient = recipients_queue.pop(0)
        smtp_config = random.choice(smtp_servers)

        try:
            # Load and personalize HTML
            html_template = get_random_html()
            dynamic_id = generate_dynamic_id()
            recipient_email_b64 = base64.b64encode(recipient.encode('utf-8')).decode('utf-8')
            personalized_html = html_template.replace('{{RECIPIENT_EMAIL}}', recipient)
            personalized_html = personalized_html.replace('{{RECIPIENT_EMAIL_BASE64}}', recipient_email_b64)
            personalized_html = personalize_html(personalized_html, dynamic_id)

            # Generate subject
            subject = get_dynamic_subject()

            # Create email message
            sender_name = sender.get('name', 'Marketing Team')
            email_msg = create_email(sender_name, sender['email'], recipient, personalized_html, subject)

            # Send email
            send_email(
                smtp_config,
                sender_name,
                sender['email'],
                sender['password'],
                recipient,
                email_msg
            )

            # Wait between 5-10 seconds
            time.sleep(random.uniform(5, 10))
        except Exception as e:
            print(Fore.RED + f"❌ Exception during processing recipient {recipient}: {e}")

    # Wait 3 minutes after each batch if there are remaining recipients
    if recipients_queue:
        print(Fore.YELLOW + "⌛ Waiting 3 minutes before next batch...")
        time.sleep(180)

print(Fore.CYAN + "🎉 All emails have been sent.")