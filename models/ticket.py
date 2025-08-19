from .base_model import BaseModel, CharField, IntegerField, DateTimeField
from .user import User
from .event import Event
from typing import Optional
from datetime import datetime

class Ticket(BaseModel):
    table_name = 'tickets'

    id = IntegerField(primary_key=True)
    user_id = IntegerField(null=False)
    event_id = IntegerField(null=False)
    seat_number = CharField(max_length=10)
    purchase_date = DateTimeField(default=lambda: datetime.now().isoformat())
    status = CharField(max_length=20, default='reserved')

    @property
    def user(self) -> Optional[User]:
        return User.get(id=self.user_id)

    @property
    def event(self) -> Optional[Event]:
        return Event.get(id=self.event_id)