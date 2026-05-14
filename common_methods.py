import random
from twilio.rest import Client

def generate_otp():
    otp = random.randint(100000, 999999)
    return otp


def send_otp(mobile_number, otp):
    account_sid = 'your_twilio_account_sid'
    auth_token = 'your_twilio_auth_token'
    client = Client(account_sid, auth_token)

    message = client.messages.create(
        body=f'Your OTP code is {otp}',
        from_='+1234567890',  # Twilio phone number
        to=f'+{mobile_number}'
    )
    return message.sid