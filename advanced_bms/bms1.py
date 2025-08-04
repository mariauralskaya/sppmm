import smtplib
import json
import random
import string
import time
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

# Load senders
with open('data/senders.json', 'r') as f:
    senders = json.load(f)

# Load recipients
with open('data/recipient.txt', 'r') as f:
    recipients = [line.strip() for line in f if line.strip()]

# Folder with HTML templates
html_folder = 'html_folder'

# List of possible subjects for dynamic variation
subject_list = [
    "Exclusive Offer Just for You!",
    "Don't Miss Out on Our Latest Deals",
    "Your Personalized Discount Inside",
    "Special Announcement from Our Team",
    "Hello! Here's Something for You"
]

# Function to generate dynamic ID
def generate_dynamic_id(length=12):
    chars = string.ascii_letters + string.digits + "!@#$%^&*()_+-="
    return ''.join(random.choice(chars) for _ in range(length))

# Function to select a random HTML template
def get_random_html():
    files = [f for f in os.listdir(html_folder) if f.endswith('.html')]
    if not files:
        raise Exception("No HTML files found in html_folder")
    selected_file = random.choice(files)
    with open(os.path.join(html_folder, selected_file), 'r', encoding='utf-8') as f:
        return f.read()

# Function to personalize HTML content
def personalize_html(html_content, dynamic_id):
    return html_content.replace('{{DYNAMIC_ID}}', dynamic_id)

# Function to pick a dynamic subject
def get_dynamic_subject():
    return random.choice(subject_list)

# Function to create email with headers for better deliverability
def create_email(sender_email, recipient_email, html_content, subject):
    msg = MIMEMultipart('alternative')
    msg['Subject'] = subject
    msg['From'] = sender_email
    msg['To'] = recipient_email
    # Add headers for deliverability
    msg['Precedence'] = ''
    msg['List-Unsubscribe'] = '<mailto:unsubscribe@yourdomain.com>'
    msg['X-Mailer'] = 'linkdin v1.0'
    msg['Reply-To'] = "no-reply"
    # You can add more headers as needed

    # Plain text fallback
    text_content = "This email contains HTML content. Please view in an HTML-compatible email client."
    part1 = MIMEText(text_content, 'plain')
    part2 = MIMEText(html_content, 'html')
    msg.attach(part1)
    msg.attach(part2)
    return msg

# Email sending function
def send_email(smtp_server, port, sender_email, sender_password, recipient_email, message):
    try:
        with smtplib.SMTP(smtp_server, port) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, recipient_email, message.as_string())
        print(f"Email sent from {sender_email} to {recipient_email}")
        return True
    except Exception as e:
        print(f"Failed to send email from {sender_email} to {recipient_email}: {e}")
        return False

# Main process
smtp_server = 'smtp.gmail.com'  # Change as needed
smtp_port = 587

recipients_queue = recipients.copy()

while recipients_queue:
    for sender in senders:
        if not recipients_queue:
            break
        recipient = recipients_queue.pop(0)

        # Generate personalized content
        html_template = get_random_html()
        dynamic_id = generate_dynamic_id()
        personalized_html = personalize_html(html_template, dynamic_id)

        # Generate dynamic subject
        subject = get_dynamic_subject()

        # Create email with headers
        msg = create_email(sender['email'], recipient, personalized_html, subject)

        # Send email
        success = send_email(
            smtp_server,
            smtp_port,
            sender['email'],
            sender['password'],
            recipient,
            msg
        )

        # Wait between emails to avoid spam filters
        wait_time = random.uniform(5, 10)
        time.sleep(wait_time)

    # Wait 3 minutes after each batch
    if recipients_queue:
        print("Waiting 3 minutes before next batch...")
        time.sleep(180)

print("All emails sent.")