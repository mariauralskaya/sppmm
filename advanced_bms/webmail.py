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
from colorama import init, Fore

init(autoreset=True)

# Load SMTP sender configurations
with open('data/senders.json', 'r', encoding='utf-8') as f:
    senders = json.load(f)

# Load recipient email addresses
with open('data/recipient.txt', 'r', encoding='utf-8') as f:
    recipients = [line.strip() for line in f if line.strip()]

# HTML template folder
html_folder = 'data/html_folder'

# Prepare diverse subject lines (~5000)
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
all_phrases = base_phrases + additional_phrases

# Generate 5000 subjects (if needed)
# subject_list = []
# for _ in range(5000):
#     phrase = random.choice(all_phrases)
#     if random.random() < 0.3:
#         code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
#         subject_list.append(f"{phrase} - 错误码 {code}")
#     else:
#         subject_list.append(phrase)

# Subject lines for specific HTML files
web_1_subject = "Important information: review your access settings"
web_2_subject = "Exceeded quota, review settings"
web_3_subject = "Message delivery incomplete - review required"

# Sender name options
sender_name_options = [
    "客服中心", "系统通知", "官方公告", "安全提醒", "账户管理",
    "系统维护", "技术支持", "管理员", "通知中心", "服务团队"
]

# Generate dynamic sender names
prefixes = ["优质", "快速", "官方", "安全", "客户", "系统", "技术", "支持", "提醒", "公告", "管理"]
suffixes = ["团队", "中心", "部门", "服务台", "支持组", "团队", "中心", "办公室", "运营", "服务"]
additional_senders = set()

while len(additional_senders) < 1000:
    name = f"{random.choice(prefixes)}{random.choice(suffixes)}"
    if random.random() < 0.3:
        name += f"{random.randint(1, 999)}"
    additional_senders.add(name)

sender_name_options.extend(list(additional_senders))

# Retry configuration
MAX_RETRIES = 3

def generate_dynamic_id(length=12):
    chars = string.ascii_letters + string.digits + "!@#$%^&*()_+-="
    return ''.join(random.choice(chars) for _ in range(length))

def get_random_html():
    files = [f for f in os.listdir(html_folder) if f.endswith('.html')]
    if not files:
        raise Exception("No HTML files found in html_folder.")
    filename = random.choice(files)
    with open(os.path.join(html_folder, filename), 'r', encoding='utf-8') as f:
        return filename, f.read()

def personalize_html(html, dynamic_id, subject):
    html = html.replace('{{DYNAMIC_ID}}', dynamic_id)
    html = html.replace('{{SUBJECT}}', subject)
    return html

def create_email(sender_name, sender_email, recipient_email, html_content, subject):
    msg = MIMEMultipart('alternative')
    msg['Subject'] = subject
    msg['From'] = formataddr(("Webmail", sender_email))
    msg['To'] = recipient_email
    msg['Message-ID'] = make_msgid()
    msg['MIME-Version'] = '1.0'
    msg['Content-Type'] = 'text/html; charset=utf-8'
    msg['Content-Language'] = 'en'
    # msg['X-Mailer'] = 'DeepAI Sender v1.0'
    msg['Precedence'] = 'auto_reply'  # Use 'auto_reply' to avoid spam filters  / bulk
    msg['List-Unsubscribe'] = '<mailto:unsubscribe@office365.com>'
    # msg['Reply-To'] = sender_email
    msg['Reply-To'] = "No Reply "

    # msg['X-Originating-IP'] = '40.101.80.194'

    # Plain text fallback
    text_content = "这封邮件包含HTML内容，请使用支持HTML的邮件客户端查看。"
    part1 = MIMEText(text_content, 'plain', 'utf-8')
    part2 = MIMEText(html_content, 'html', 'utf-8')
    msg.attach(part1)
    msg.attach(part2)
    return msg

def get_random_sender(exclude_email=None):
    """Get a random sender, optionally excluding one email."""
    available = senders.copy()
    if exclude_email:
        available = [s for s in available if s['email'] != exclude_email]
    if not available:
        return None
    return random.choice(available)

def send_email(smtp_cfg, sender_email, sender_pwd, recipient_email, message):
    try:
        with smtplib.SMTP(smtp_cfg['host'], smtp_cfg['port']) as server:
            server.starttls()
            server.login(sender_email, sender_pwd)
            server.sendmail(sender_email, recipient_email, message.as_string())
        print(Fore.GREEN + f"✅ {sender_email} -> {recipient_email} via {smtp_cfg['host']}")
        return True
    except Exception as e:
        print(Fore.RED + f"❌ {sender_email} -> {recipient_email} via {smtp_cfg['host']} : {e}")
        return False

# Initialize the recipient retries dictionary
recipient_retries = {}

# Main process
recipients_queue = recipients.copy()

try:
    while recipients_queue:
        for initial_sender in senders:
            if not recipients_queue:
                break
            recipient = recipients_queue.pop(0)
            if recipient not in recipient_retries:
                recipient_retries[recipient] = 0

            # Shuffle SMTP servers for load balancing
            smtp_list = ['smtp.gmail.com']  # Replace or expand with actual configs
            # For demonstration, we use one SMTP server; replace with your configs
            smtp_list = [{'host': 'smtp.gmail.com', 'port': 587}]

            sent = False
            current_sender = initial_sender
            retries_attempted = 0

            # Detect which HTML file is used to assign subject
            filename, _ = get_random_html()
            filename_lower = filename.lower()

            # Determine subject based on filename
            if 'web1' in filename_lower:
                subject = web_1_subject
            elif 'web2' in filename_lower:
                subject = web_2_subject
            elif 'web3' in filename_lower:
                subject = web_3_subject
            else:
                # fallback
                subject = random.choice(all_phrases)

            while retries_attempted < MAX_RETRIES:
                smtp_cfg = random.choice(smtp_list)
                try:
                    # Select a random sender for each attempt
                    current_sender = get_random_sender()
                    sender_name = random.choice(sender_name_options)

                    html_template = get_random_html()[1]
                    dynamic_id = generate_dynamic_id()

                    html_content = html_template
                    html_content = html_content.replace('{{RECIPIENT_EMAIL}}', recipient)
                    html_content = html_content.replace('{{MSG_CONTENT}}', subject)
                    html_content = html_content.replace(
                        '{{RECIPIENT_EMAIL_BASE64}}',
                        base64.b64encode(recipient.encode('utf-8')).decode('utf-8')
                    )
                    # Personalize HTML with dynamic id and subject
                    html_content = personalize_html(html_content, dynamic_id, subject)

                    email_msg = create_email(sender_name, current_sender['email'], recipient, html_content, subject)

                    if send_email(smtp_cfg, current_sender['email'], current_sender['password'], recipient, email_msg):
                        sent = True
                        break
                except Exception as e:
                    print(Fore.RED + f"Error with sender {current_sender['email']} for {recipient}: {e}")
                    retries_attempted += 1
                    print(Fore.YELLOW + f"Retrying with a different sender (Attempt {retries_attempted})")
            if not sent:
                # All retries failed, re-queue or mark as failed
                recipient_retries[recipient] += 1
                if recipient_retries[recipient] < MAX_RETRIES:
                    recipients.append(recipient)
                    print(Fore.YELLOW + f"Re-queued {recipient} for retry ({recipient_retries[recipient]}/{MAX_RETRIES})")
                else:
                    print(Fore.RED + f"Failed to send to {recipient} after {MAX_RETRIES} attempts.")
            else:
                print(Fore.GREEN + f"Successfully sent to {recipient}")

            time.sleep(random.uniform(1, 2))
        if recipients:
            print(Fore.YELLOW + "Waiting 5 seconds before next batch...")
            time.sleep(5)
    print(Fore.CYAN + "🎉 All emails processed.")
except Exception as e:
    print(Fore.RED + f"Unexpected error: {e}")