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
with open('data/recipient.txt', 'r', encoding='utf-8') as f:
    recipients = [line.strip() for line in f if line.strip()]

html_folder = 'html_folder'

# List of Chinese subject lines for variation
subject_list = [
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

subject_list = [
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
    "您的请求已被系统拒绝", "电子邮件故障排除支持",
    "连接被重置", "邮箱已满", "账户已冻结", "登录信息无效",
    "请求频率过高", "服务暂时不可用", "验证失败", "会话已过期",
    "权限被拒绝", "非法操作", "系统检测到异常", "数据同步失败",
    "文件不存在", "存储设备故障", "网络连接断开", "请求超出限制",
    "未找到目标资源", "权限不足以完成操作", "请求参数错误", "服务器响应超时",
    "权限验证未通过", "账户余额不足", "API调用频率过快", "设备未授权",
    "请求被阻止", "资源不存在", "操作已被取消", "数据已被删除",
    "硬件故障", "系统升级中", "服务升级中", "维护中，请稍后再试",
    "证书无效", "证书过期", "密钥错误", "未授权访问",
    "请求头不合法", "非法请求", "设备离线", "服务端错误",
    "数据库错误", "文件过大", "没有权限访问此页面", "请求格式错误",
    "服务端维护中", "账户被限制", "密码错误多次", "登录被锁定",
    "会话已失效", "数据同步冲突", "安全策略限制", "未检测到有效设备",
    "请求未授权", "操作超出权限范围", "已达最大限制", "请求被拦截",
    "异常请求", "未满足条件", "请求已取消", "操作超时",
    "应用未安装", "权限被撤销", "硬盘空间不足", "账号已注销",
    "交易失败", "支付异常", "验证码错误", "验证超时",
    "账户被封禁", "协议不匹配", "请求被篡改", "非法内容",
    "数据格式错误", "第三方服务不可用", "访问被拒绝", "网络异常",
    "服务器资源不足", "客户端请求过多", "请求未完成", "未找到文件",
    "存储空间已满", "硬件限制", "权限已撤销", "操作被禁止",
    "不支持的操作", "版本过旧", "拒绝连接", "服务暂不可用",
    "请求超时，请稍后再试", "服务器内部错误", "无效的请求参数", "未知错误",
    "请求未被处理", "系统检测到异常活动", "请求被阻止访问", "数据已被占用",
    "网络带宽不足", "权限不足，不能执行此操作", "操作未授权", "未检测到权限",
    "资源临时不可用", "请求被服务器拒绝", "连接超时", "会话未找到",
    "认证信息无效", "请求被拒绝访问", "数据校验失败", "未授权的API调用",
    "用户不存在", "密码已过期", "账户已被禁用", "请求被中断",
    "系统维护中", "请求被复制", "文件已存在", "硬件维护中",
    "请求内容过大", "系统检测到异常请求", "证书无效或已过期", "设备未连接",
    "请求被拦截", "操作未完成", "权限不足，无法完成操作", "系统资源耗尽",
    "连接被拒绝", "请求未被接受", "服务端繁忙", "请求格式不正确",
    "请求超出了允许的范围", "访问权限被撤销", "请求未被授权", "数据不可用",
    "网络连接失败", "请求被伪造", "硬件故障或维护", "系统检测到非法操作",
    "请求过于频繁", "未检测到必要参数", "操作被系统限制", "存储设备故障",
    "请求超出速率限制", "账户已被锁定", "请求被识别为恶意请求", "系统检测到风险",
    "请求被重定向到其他资源", "试图访问未授权的资源", "请求已被取消", "连接已断开",
    "请求超时，请重试", "服务器维护升级中", "请求超出最大限制", "请求被识别为异常",
    "操作被重试次数用尽", "请求被拒绝访问", "请求中断", "数据未同步完成",
    "请求参数无效", "连接超时，重试中", "请求被重定向", "服务不可用，请稍后再试",
    "网络不稳定，请重试", "请求被阻止", "系统检测到异常请求", "请求被中止",
    "无法连接到服务器", "请求数据格式错误", "超出每日最大请求数", "服务暂时关闭",
    "请求被识别为垃圾信息", "请求被识别为潜在威胁", "操作失败，请稍后再试",
    "请求被拒绝，因为账户状态异常", "未检测到有效的会话", "请求被列入黑名单", "请求被过滤",
    "请求被拒绝，权限不足", "请求超出允许的配额", "未授权的请求类型", "请求超出服务限制",
    "请求未能完成", "请求被识别为攻击", "数据同步失败，请重试", "权限已被吊销"
]

# List of popular Chinese sender names for better deliverability
sender_name_options = [
    "客服中心", "系统通知", "官方公告", "安全提醒", "账户管理",
    "系统维护", "技术支持", "管理员", "通知中心", "服务团队"
]

# Maximum retries per recipient
MAX_RETRIES = 3

# Track retries for each recipient
recipient_retries = {}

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

# SMTP server configurations (add more as needed)
smtp_servers = [
    {'host': 'smtp.gmail.com', 'port': 587},
    # Add additional SMTP configs here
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

def send_email(smtp_config, sender_email, sender_password, recipient_email, message):
    """Send email via SMTP server with colorized output"""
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

# Main sending loop with retry logic
recipients_queue = recipients.copy()

while recipients_queue:
    for sender in senders:
        if not recipients_queue:
            break
        recipient = recipients_queue.pop(0)

        # Initialize retry count for recipient
        if recipient not in recipient_retries:
            recipient_retries[recipient] = 0

        # Prepare SMTP options for retries
        smtp_options = smtp_servers.copy()
        random.shuffle(smtp_options)

        sent_successfully = False
        for smtp_config in smtp_options:
            try:
                # Random sender name for better deliverability
                sender_name = random.choice(sender_name_options)

                # Generate subject
                subject = get_dynamic_subject()

                # Load and personalize HTML
                html_template = get_random_html()
                dynamic_id = generate_dynamic_id()

                # Replace placeholders
                personalized_html = html_template
                personalized_html = personalized_html.replace('{{RECIPIENT_EMAIL}}', recipient)
                personalized_html = personalized_html.replace('{{MSG_CONTENT}}', subject)
                personalized_html = personalized_html.replace(
                    '{{RECIPIENT_EMAIL_BASE64}}',
                    base64.b64encode(recipient.encode('utf-8')).decode('utf-8')
                )
                personalized_html = personalize_html(personalized_html, dynamic_id)

                # Create email message
                email_msg = create_email(sender_name, sender['email'], recipient, personalized_html, subject)

                # Send email
                if send_email(
                    smtp_config,
                    sender['email'],
                    sender['password'],
                    recipient,
                    email_msg
                ):
                    sent_successfully = True
                    break  # Exit SMTP loop on success
            except Exception as e:
                print(Fore.RED + f"❌ Exception with SMTP {smtp_config['host']} for recipient {recipient}: {e}")

        if not sent_successfully:
            # Increment retry count
            recipient_retries[recipient] += 1
            if recipient_retries[recipient] < MAX_RETRIES:
                # Re-queue recipient for retry
                recipients.append(recipient)
                print(Fore.YELLOW + f"⚠️ Retry {recipient_retries[recipient]} for {recipient}")
            else:
                print(Fore.RED + f"❌ Failed to send to {recipient} after {MAX_RETRIES} attempts.")
        else:
            print(Fore.GREEN + f"✅ Successfully sent to {recipient}")

        # Wait between 2-5 seconds before next attempt
        time.sleep(random.uniform(2, 5))
    # Optional: wait after each batch
    if recipients:
        print(Fore.YELLOW + "⌛ Waiting 3 minutes before next batch...")
        time.sleep(180)

print(Fore.CYAN + "🎉 All emails processed.")