from models.base_model import BaseModel
from models.user import User
from models.event import Event
from models.ticket import Ticket
from models.verification_code import VerificationCode
from faker import Faker
import random
from datetime import datetime, timedelta

def initialize_database():
    with BaseModel.transaction():
        User.create_table()
        Event.create_table()
        Ticket.create_table()
        VerificationCode.create_table()
        User.update_schema()
        Event.update_schema()
        Ticket.update_schema()
        VerificationCode.update_schema()
    demo()

def demo():
    fake = Faker('en_UK')
    Faker.seed(0)
    random.seed(0)

    with BaseModel.transaction():
        BaseModel._execute("DELETE FROM tickets")
        BaseModel._execute("DELETE FROM users")
        BaseModel._execute("DELETE FROM events")
        BaseModel._execute("DELETE FROM verification_codes")

    users = []
    for _ in range(10):
        user = User(
            name=fake.first_name(),
            email=fake.email(),
            phone=fake.msisdn()[:11]
        )
        user.save()
        users.append(user)

    event_titles_base = [
        "Music Festival", "Tech Summit", "Art Exhibition", "Food Carnival", "Film Premiere",
        "Comedy Night", "Dance Workshop", "Book Fair", "Science Expo", "Fashion Show",
        "Gaming Tournament", "Jazz Concert", "Theater Play", "Photography Workshop", "Cultural Fest",
        "Startup Pitch", "Yoga Retreat", "Poetry Slam", "Wine Tasting", "Marathon Run"
    ]
    event_titles = []
    for i in range(40):
        if i < len(event_titles_base):
            event_titles.append(event_titles_base[i])
        else:
            event_titles.append(f"Event {i+1} - {fake.catch_phrase()}")

    times = [f"{hour:02d}:00" for hour in range(8, 23)]
    base_date = datetime(2025, 7, 1)

    events = []
    for i in range(40):
        event_date = (base_date + timedelta(days=i)).strftime("%Y-%m-%d")
        event = Event(
            title=event_titles[i],
            date=event_date,
            time=random.choice(times),
            capacity=random.randint(50, 200),
            description=f"{event_titles[i]} - Enjoy a great event!"
        )
        event.save()
        events.append(event)

    for user in users[:5]:
        event = random.choice(events)
        seat_number = str(random.randint(1, event.capacity))
        ticket = Ticket(user_id=user.id, event_id=event.id, seat_number=seat_number)
        ticket.save()