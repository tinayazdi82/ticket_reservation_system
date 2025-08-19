from .base_model import BaseModel, CharField, IntegerField

class User(BaseModel):
    table_name = 'users'

    id = IntegerField(primary_key=True)
    name = CharField(max_length=100, null=False)
    email = CharField(max_length=255, unique=True, null=False)
    phone = CharField(max_length=20, null=True)