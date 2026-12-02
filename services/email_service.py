import os
import smtplib
import ssl
from email.message import EmailMessage

from dotenv import load_dotenv

load_dotenv()


class EmailService:

    @staticmethod
    def send_customer_alert(recipient, subject, body):

        required_settings = (
            "SMTP_HOST",
            "SMTP_USERNAME",
            "SMTP_PASSWORD",
            "SMTP_FROM_EMAIL",
        )
        missing_settings = [
            setting
            for setting in required_settings
            if not os.getenv(setting)
        ]
        if missing_settings:
            raise RuntimeError(
                "Email sending is not configured. Set "
                + ", ".join(missing_settings)
                + " in your environment."
            )

        message = EmailMessage()
        message["From"] = os.environ["SMTP_FROM_EMAIL"]
        message["To"] = recipient
        message["Subject"] = subject
        message.set_content(body)

        host = os.environ["SMTP_HOST"]
        port = int(os.getenv("SMTP_PORT", "587"))
        username = os.environ["SMTP_USERNAME"]
        password = os.environ["SMTP_PASSWORD"]

        if port == 465:
            smtp_connection = smtplib.SMTP_SSL(
                host,
                port,
                timeout=20,
                context=ssl.create_default_context(),
            )
        else:
            smtp_connection = smtplib.SMTP(
                host,
                port,
                timeout=20,
            )

        with smtp_connection as smtp:
            smtp.ehlo()
            if port != 465:
                smtp.starttls(context=ssl.create_default_context())
                smtp.ehlo()
            smtp.login(username, password)
            smtp.send_message(message)
