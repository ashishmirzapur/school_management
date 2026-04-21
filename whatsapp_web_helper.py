# whatsapp_web_helper.py  (Send pre-filled WhatsApp Web message – user presses Send)

import webbrowser
from urllib.parse import quote_plus
from otp_helper import generate_otp_with_expiry


def send_otp_via_whatsapp_web(raw_phone: str):
    """
    raw_phone: e.g. '9876543210', '0987 654 3210', '+919876543210'
    Returns: (otp, expires_at)
    - Browser me https://web.whatsapp.com send page open hoga.
    - User ko Send button manually press karna hoga.
    """
    # Normalize phone -> only digits, ensure country code present
    phone = raw_phone.strip().replace(" ", "")
    if phone.startswith("+"):
        phone = phone[1:]
    if phone.startswith("0"):
        # assume Indian number, add 91
        phone = "91" + phone.lstrip("0")
    if not phone.startswith("91") and len(phone) <= 10:
        # default 91 if no country code
        phone = "91" + phone

    otp, expires_at = generate_otp_with_expiry(minutes=5)
    msg = f"Your SCHOOL PRO OTP is {otp}. It is valid for 5 minutes."

    url = f"https://web.whatsapp.com/send?phone={phone}&text={quote_plus(msg)}"
    webbrowser.open(url)

    return otp, expires_at
