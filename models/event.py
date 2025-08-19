from .base_model import BaseModel, CharField, IntegerField

class Event(BaseModel):
    table_name = 'events'

    id = IntegerField(primary_key=True)
    title = CharField(max_length=200, null=False)
    date = CharField(max_length=10)
    time = CharField(max_length=5, null=True)
    capacity = IntegerField(default=100)
    description = CharField(max_length=500, null=True)