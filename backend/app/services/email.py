from datetime import date, datetime, timezone

from aiosmtplib import SMTP
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from app.config import settings


async def send_reminder_email(to_email: str, subject: str, content: str) -> bool:
    """Send a reminder email using SMTP."""
    if not settings.SMTP_HOST:
        return False

    msg = MIMEMultipart()
    msg["From"] = settings.SMTP_FROM
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(content, "html", "utf-8"))

    try:
        smtp = SMTP(
            hostname=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            use_tls=settings.SMTP_PORT == 587,
        )
        await smtp.connect()
        if settings.SMTP_USER:
            await smtp.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        await smtp.send_message(msg)
        await smtp.quit()
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False


def build_reminder_content(
    car_info: str,
    reminder_type: str,
    target_date: date | None,
    target_mileage: int | None,
    current_mileage: int = 0,
) -> tuple[str, str]:
    """Build email subject and content for a reminder."""
    subject = f"【CarLog】保养提醒 - {car_info}"

    lines = [
        f"<h2>保养提醒 - {car_info}</h2>",
        "<hr>",
    ]

    if reminder_type in ("time", "both") and target_date:
        days_left = (target_date - date.today()).days
        if days_left <= 0:
            lines.append(f"<p><strong>⏰ 时间提醒已到期！</strong> 目标日期：{target_date}</p>")
        else:
            lines.append(f"<p><strong>⏰ 时间提醒：</strong> 目标日期 {target_date}，还有 {days_left} 天</p>")

    if reminder_type in ("km", "both") and target_mileage:
        remaining = target_mileage - current_mileage
        if remaining <= 0:
            lines.append(f"<p><strong>🚗 里程提醒已到期！</strong> 目标里程：{target_mileage}km，当前里程：{current_mileage}km</p>")
        else:
            lines.append(f"<p><strong>🚗 里程提醒：</strong> 目标里程 {target_mileage}km，当前 {current_mileage}km，还差 {remaining}km</p>")

    lines.append("<hr>")
    lines.append("<p>请及时安排保养，保持车辆良好状态。</p>")
    lines.append("<p><small>此邮件由 CarLog 自动发送，请勿回复。</small></p>")

    return subject, "\n".join(lines)