from .base_model import BaseModel, CharField, IntegerField, DateTimeField
from datetime import datetime, timedelta

class VerificationCode(BaseModel):
    table_name = 'verification_codes'

    id = IntegerField(primary_key=True)
    user_id = IntegerField(null=False)
    code = CharField(max_length=6, null=False)
    created_at = DateTimeField(default=lambda: datetime.now().isoformat())
    expires_at = DateTimeField(default=lambda: (datetime.now() + timedelta(minutes=10)).isoformat())
    used = IntegerField(default=0)  # 0: unused, 1: used