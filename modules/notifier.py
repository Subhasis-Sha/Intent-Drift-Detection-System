from twilio.rest import Client
import config

def send_alert(message):
    try:
        client = Client(
            config.TWILIO_ACCOUNT_SID,
            config.TWILIO_AUTH_TOKEN
        )
        sms = client.messages.create(
            body=message,
            from_=config.TWILIO_PHONE_NUMBER,
            to=config.USER_PHONE_NUMBER
        )
        print("SMS Alert Sent Successfully, SID:", sms.sid)
    except Exception as e:
        print("SMS sending failed:", e)

if __name__ == "__main__":
    send_alert("FocusDrift AI Test alert notification.")