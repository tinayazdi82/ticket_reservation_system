import re
from email_validator import validate_email, EmailNotValidError

def is_valid_phone(phone: str) -> bool:
    return phone.isdigit() and len(phone) == 11

def is_valid_username(name: str) -> bool:
    return bool(re.fullmatch(r'[A-Za-z]+', name))

def is_valid_seat_number(seat: str, capacity: int) -> bool:
    if not seat.isdigit():
        return False
    seat_num = int(seat)
    return 1 <= seat_num <= capacity

def validate_email_format(email: str) -> bool:
    try:
        validate_email(email, check_deliverability=False)
        return True
    except EmailNotValidError:
        return False