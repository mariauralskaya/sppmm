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

# Initialize colorama for colorful console output
init(autoreset=True)

# Load sender configurations with multiple SMTP accounts
with open('data/senders.json', 'r', encoding='utf-8') as f:
    senders = json.load(f)

# Load recipient email addresses from file
with open('data/recipient.txt', 'r', encoding='utf-8') as f:
    recipients = [line.strip() for line in f if line.strip()]

# Folder containing HTML templates
html_folder = 'html_folder'

# Generate a large, diverse list of about 5000 subject lines
import string

# Base list of common Chinese subject phrases
base_phrases = [
    "拒绝访问", "访问超载", "访问受限", "访问超时",
    "帐号已被屏蔽，请联系客服", "帐号被暂停", "连接失败", "连接丢失，请检查网络",
    "数据丢失", "磁盘已满", "错误代码", "超出允许范围", "超出限制",
    "文件已损坏", "文件格式不支持", "磁盘空间不足，无法保存", "权限不足",
    "权限不足，无法访问", "存储空间不足", "操作无效", "请求无效",
    "网络错误", "网络超载", "操作受限", "超出配额", "请求被拒绝",
    "请求受限", "请求超时", "资源超出限制", "服务器繁忙，请稍后重试",
    "服务器维护", "服务器超载", "服务不可用", "系统繁忙",
    "系统繁忙，请稍后重试", "系统错误", "此操作已被管理员限制",
    "流量限制", "流量超载，请稍后重试", "未经授权的访问",
    "您的请求已被系统拒绝", "电子邮件故障排除支持"
]

# Additional phrases to increase diversity
additional_phrases = [
    "连接被重置", "邮箱已满", "账户已冻结", "登录信息无效",
    "请求频率过高", "服务暂时不可用", "验证失败", "会话已过期",
    "权限被拒绝", "非法操作", "系统检测到异常", "数据同步失败",
    "文件不存在", "存储设备故障", "网络连接断开", "请求超出限制",
    "未找到目标资源", "权限不足以完成操作", "请求参数错误", "服务器响应超时",
    "权限验证未通过", "账户余额不足", "API调用频率过快", "设备未授权",
    "请求被阻止", "资源不存在", "操作已被取消", "数据已被删除",
    "硬件故障", "系统升级中", "服务升级中", "维护中，请稍后再试",
    "证书无效", "证书过期", "密钥错误", "未授权访问",
    "请求头不合法", "非法请求", "设备离线", "服务端错误"
]

# Combine all phrases
all_phrases = base_phrases + additional_phrases

# Generate 5000 unique subject lines with variation
subject_list = []
for _ in range(5000):
    phrase = random.choice(all_phrases)
    # With 30% probability, add a random error code or number for variation
    if random.random() < 0.3:
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
        subject_list.append(f"{phrase} - 错误码 {code}")
    else:
        subject_list.append(phrase)

# List of sender names for variety
sender_name_options = [
    "客服中心", "系统通知", "官方公告", "安全提醒", "账户管理",
    "系统维护", "技术支持", "管理员", "通知中心", "服务团队"
]

# --- Begin: Generate additional sender names dynamically ---
import time

# Common prefixes and suffixes for generating variations
prefixes = ["优质", "快速", "官方", "安全", "客户", "系统", "技术", "支持", "提醒", "公告", "管理"]
suffixes = ["团队", "中心", "部门", "服务台", "支持组", "团队", "中心", "办公室", "运营", "服务"]

additional_senders = set()

while len(additional_senders) < 1000:
    prefix = random.choice(prefixes)
    suffix = random.choice(suffixes)
    name = f"{prefix}{suffix}"
    # Optionally, add numbers for more variety
    if random.random() < 0.3:
        name += f"{random.randint(1, 999)}"
    additional_senders.add(name)

# Append to the original list
sender_name_options.extend(list(additional_senders))
# --- End: Generate additional sender names ---

# Set max retry attempts per recipient
MAX_RETRIES = 3
recipient_retries = {}  # Dict to track retries per recipient

def generate_dynamic_id(length=12):
    """Generate a random dynamic ID string"""
    chars = string.ascii_letters + string.digits + "!@#$%^&*()_+-="
    return ''.join(random.choice(chars) for _ in range(length))

def get_random_html():
    """Randomly select an HTML template from the folder"""
    files = [f for f in os.listdir(html_folder) if f.endswith('.html')]
    if not files:
        raise Exception("No HTML files found in html_folder")
    selected_file = random.choice(files)
    with open(os.path.join(html_folder, selected_file), 'r', encoding='utf-8') as f:
        return f.read()

def personalize_html(html_content, dynamic_id):
    """Replace placeholder with dynamic ID in HTML content"""
    return html_content.replace('{{DYNAMIC_ID}}', dynamic_id)

def get_dynamic_subject():
    """Pick a random subject line from the list"""
    return random.choice(subject_list)

# Define SMTP server configurations (can add more)
smtp_servers = [
    {'host': 'smtp.gmail.com', 'port': 587},
    # Add more SMTP configurations if available
]

def create_email(sender_name, sender_email, recipient_email, html_content, subject):
    """Create an email message with proper headers for Chinese inboxes"""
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
    msg['X-Originating-IP'] = '127.0.0.1'  # Replace with actual IP if needed

    # Plain text fallback version
    text_content = "这封邮件包含HTML内容，请使用支持HTML的邮件客户端查看。"
    part1 = MIMEText(text_content, 'plain', 'utf-8')
    part2 = MIMEText(html_content, 'html', 'utf-8')
    msg.attach(part1)
    msg.attach(part2)
    return msg

def send_email(smtp_config, sender_email, sender_password, recipient_email, message):
    """Send email via SMTP server"""
    try:
        with smtplib.SMTP(smtp_config['host'], smtp_config['port']) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, recipient_email, message.as_string())
        print(Fore.GREEN + f"✅ Success: {sender_email} -> {recipient_email} via {smtp_config['host']}")
        return True
    except Exception as e:
        print(Fore.RED + f"❌ Failure: {sender_email} -> {recipient_email} via {smtp_config['host']} | {e}")
        return False

# List to hold recipients to process
recipients_queue = recipients.copy()

# Main loop to process all recipients with retries
while recipients_queue:
    for sender in senders:
        if not recipients_queue:
            break
        recipient = recipients_queue.pop(0)

        # Initialize retry count if not present
        if recipient not in recipient_retries:
            recipient_retries[recipient] = 0

        # Shuffle SMTP options for load distribution
        smtp_options = smtp_servers.copy()
        random.shuffle(smtp_options)

        sent_successfully = False
        for smtp_config in smtp_options:
            try:
                # Randomly select sender name for better deliverability
                sender_name = random.choice(sender_name_options)

                # Generate a random subject line
                subject = get_dynamic_subject()

                # Load and personalize HTML template
                html_template = get_random_html()
                dynamic_id = generate_dynamic_id()

                # Replace placeholders in HTML
                personalized_html = html_template
                personalized_html = personalized_html.replace('{{RECIPIENT_EMAIL}}', recipient)
                personalized_html = personalized_html.replace('{{MSG_CONTENT}}', subject)
                personalized_html = personalized_html.replace(
                    '{{RECIPIENT_EMAIL_BASE64}}', 
                    base64.b64encode(recipient.encode('utf-8')).decode('utf-8')
                )
                personalized_html = personalize_html(personalized_html, dynamic_id)

                # Create email message object
                email_msg = create_email(sender_name, sender['email'], recipient, personalized_html, subject)

                # Send the email
                if send_email(smtp_config, sender['email'], sender['password'], recipient, email_msg):
                    sent_successfully = True
                    break  # Exit SMTP loop on success
            except Exception as e:
                print(Fore.RED + f"❌ SMTP error on {smtp_config['host']} for {recipient}: {e}")

        # Handle retries if sending failed
        if not sent_successfully:
            recipient_retries[recipient] += 1
            if recipient_retries[recipient] < MAX_RETRIES:
                # Re-queue recipient for another attempt
                recipients.append(recipient)
                print(Fore.YELLOW + f"⚠️ Retry {recipient_retries[recipient]} for {recipient}")
            else:
                # Max retries reached, log failure
                print(Fore.RED + f"❌ Failed to send to {recipient} after {MAX_RETRIES} attempts.")
        else:
            print(Fore.GREEN + f"✅ Successfully sent to {recipient}")

        # Wait randomly between 2-5 seconds before next email
        time.sleep(random.uniform(2, 5))
    # After each batch, wait 3 minutes before next
    if recipients:
        print(Fore.YELLOW + "⌛ Waiting 3 minutes before next batch...")
        time.sleep(180)

print(Fore.CYAN + "🎉 All emails processed.")