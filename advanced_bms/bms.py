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

# Folder containing HTML templates
html_folder = 'html_folder'

# Function to generate a dynamic ID
def generate_dynamic_id(length=12):
    chars = string.ascii_letters + string.digits + "!@#$%^&*()_+-="
    return ''.join(random.choice(chars) for _ in range(length))

# Function to randomly select an HTML template
def get_random_html():
    files = [f for f in os.listdir(html_folder) if f.endswith('.html')]
    if not files:
        raise Exception("No HTML files found in html_folder")
    selected_file = random.choice(files)
    with open(os.path.join(html_folder, selected_file), 'r', encoding='utf-8') as f:
        return f.read()

# Function to personalize HTML content
def personalize_html(html_content, dynamic_id):
    # Insert dynamic ID into HTML, assuming placeholder {{DYNAMIC_ID}} exists
    return html_content.replace('{{DYNAMIC_ID}}', dynamic_id)

# Email sending function
def send_email(smtp_server, port, sender_email, sender_password, recipient_email, html_content):
    msg = MIMEMultipart('alternative')
    msg['Subject'] = "Your Subject Here"
    msg['From'] = sender_email
    msg['To'] = recipient_email

    # Attach the HTML content
    part = MIMEText(html_content, 'html')
    msg.attach(part)

    try:
        with smtplib.SMTP(smtp_server, port) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, recipient_email, msg.as_string())
        print(f"Email sent from {sender_email} to {recipient_email}")
        return True
    except Exception as e:
        print(f"Failed to send email from {sender_email} to {recipient_email}: {e}")
        return False

# Main process
smtp_server = 'smtp.gmail.com'  # Change if needed
smtp_port = 587

# Copy recipient list to process
recipients_queue = recipients.copy()

while recipients_queue:
    for sender in senders:
        if not recipients_queue:
            break  # No more recipients

        recipient = recipients_queue.pop(0)

        # Select and personalize HTML
        html_template = get_random_html()
        dynamic_id = generate_dynamic_id()
        personalized_html = personalize_html(html_template, dynamic_id)

        # Send email
        success = send_email(
            smtp_server,
            smtp_port,
            sender['email'],
            sender['password'],
            recipient,
            personalized_html
        )

        # Wait 5-10 seconds before next sender
        wait_time = random.uniform(5, 10)
        time.sleep(wait_time)

    # Wait 3 minutes after each batch
    if recipients_queue:
        print("Waiting 3 minutes before next batch...")
        time.sleep(180)

print("All emails sent.")