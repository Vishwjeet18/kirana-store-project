from urllib.parse import quote


def create_whatsapp_link(phone, message):
    phone = (phone or "").strip()
    if phone.startswith("+"):
        phone = phone[1:]
    if phone:
        return f"https://wa.me/{phone}?text={quote(message)}"
    return f"https://wa.me/?text={quote(message)}"
