from datetime import date, datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import async_session
from app.models.car import Car
from app.models.reminder import Reminder
from app.models.user import User
from app.services.email import send_reminder_email, build_reminder_content


async def check_and_send_reminders():
    """
    Scheduled task: check all active reminders and send emails for those that are due.
    Called periodically (e.g., every hour).
    """
    async with async_session() as db:
        result = await db.execute(
            select(Reminder).where(Reminder.is_active == True)
        )
        reminders = result.scalars().all()

        today = date.today()

        for reminder in reminders:
            # Get car info
            car_result = await db.execute(select(Car).where(Car.id == reminder.car_id))
            car = car_result.scalar_one_or_none()
            if car is None:
                continue

            # Get user email
            user_result = await db.execute(select(User).where(User.id == car.user_id))
            user = user_result.scalar_one_or_none()
            if user is None:
                continue

            to_email = user.notification_email or user.email

            should_notify = False

            # Check time-based reminder
            if reminder.reminder_type in ("time", "both") and reminder.target_date:
                if today >= reminder.target_date:
                    should_notify = True

            # Check mileage-based reminder
            if reminder.reminder_type in ("km", "both") and reminder.target_mileage:
                if car.current_mileage >= reminder.target_mileage:
                    should_notify = True

            if should_notify:
                car_info = f"{car.brand or ''} {car.model or ''}".strip() or f"车辆({car.plate_number or car.id})"

                subject, content = build_reminder_content(
                    car_info=car_info,
                    reminder_type=reminder.reminder_type,
                    target_date=reminder.target_date,
                    target_mileage=reminder.target_mileage,
                    current_mileage=car.current_mileage,
                )

                success = await send_reminder_email(to_email, subject, content)

                if success:
                    reminder.last_notified_at = datetime.now(timezone.utc)
                    await db.commit()