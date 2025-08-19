from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLineEdit, QLabel, QTableWidget, QTableWidgetItem,
                             QComboBox, QMessageBox, QGridLayout, QListWidget,
                             QListWidgetItem)
from PyQt5.QtCore import Qt
from .styles import STYLESHEET
from models.user import User
from models.event import Event
from models.ticket import Ticket
from models.verification_code import VerificationCode
from utils.validators import is_valid_phone, is_valid_username, is_valid_seat_number, validate_email_format
from utils.helpers import generate_verification_code
from database.db_setup import demo
from datetime import datetime

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Ticket Reservation System")
        self.setGeometry(100, 100, 800, 600)
        self.setStyleSheet(STYLESHEET)

        # Initialize instance variables
        self.current_user_id = None
        self.current_event_id = None
        self.current_verification_code = None

        # Main widget and layout
        self.main_widget = QWidget()
        self.setCentralWidget(self.main_widget)
        self.main_layout = QVBoxLayout()
        self.main_widget.setLayout(self.main_layout)

        # Initial page: User selection or new user
        self.show_user_selection_page()

    def show_user_selection_page(self):
        self.clear_layout(self.main_layout)
        self.main_layout.addWidget(QLabel("Welcome to Ticket Reservation System", alignment=Qt.AlignCenter))

        # New user form
        form_widget = QWidget()
        form_layout = QGridLayout()
        form_widget.setLayout(form_layout)

        self.name_input = QLineEdit()
        self.email_input = QLineEdit()
        self.phone_input = QLineEdit()

        form_layout.addWidget(QLabel("Name (letters only):"), 0, 0)
        form_layout.addWidget(self.name_input, 0, 1)
        form_layout.addWidget(QLabel("Email:"), 1, 0)
        form_layout.addWidget(self.email_input, 1, 1)
        form_layout.addWidget(QLabel("Phone (11 digits):"), 2, 0)
        form_layout.addWidget(self.phone_input, 2, 1)

        add_user_btn = QPushButton("Add New User")
        add_user_btn.clicked.connect(self.add_new_user)
        form_layout.addWidget(add_user_btn, 3, 0, 1, 2)

        self.main_layout.addWidget(form_widget)

        # Existing users list
        self.users_list = QListWidget()
        self.users_list.itemClicked.connect(self.select_existing_user)
        self.update_users_list()
        self.main_layout.addWidget(QLabel("Existing Users:"))
        self.main_layout.addWidget(self.users_list)

        # Demo button
        demo_btn = QPushButton("Setup Demo Data")
        demo_btn.clicked.connect(self.setup_demo)
        self.main_layout.addWidget(demo_btn)
        self.main_layout.addStretch()

    def show_verification_page(self, user_id, verification_code):
        self.current_user_id = user_id
        self.current_verification_code = verification_code
        self.clear_layout(self.main_layout)
        self.main_layout.addWidget(QLabel("کد تأیید را وارد کنید", alignment=Qt.AlignCenter))

        # Display verification code for demo purposes
        code_label = QLabel(f"کد تأیید (برای دمو): {verification_code}\nاین کد تا 10 دقیقه معتبر است.")
        code_label.setAlignment(Qt.AlignCenter)
        self.main_layout.addWidget(code_label)

        form_widget = QWidget()
        form_layout = QGridLayout()
        form_widget.setLayout(form_layout)

        self.code_input = QLineEdit()
        form_layout.addWidget(QLabel("کد تأیید:"), 0, 0)
        form_layout.addWidget(self.code_input, 0, 1)

        verify_btn = QPushButton("تأیید کد")
        verify_btn.clicked.connect(self.verify_code)
        form_layout.addWidget(verify_btn, 1, 0, 1, 2)

        back_btn = QPushButton("بازگشت")
        back_btn.clicked.connect(self.show_user_selection_page)
        form_layout.addWidget(back_btn, 2, 0, 1, 2)

        self.main_layout.addWidget(form_widget)
        self.main_layout.addStretch()

    def show_event_selection_page(self, user_id):
        self.current_user_id = user_id
        self.clear_layout(self.main_layout)
        user = User.get(id=user_id)
        self.main_layout.addWidget(QLabel(f"Select Event for {user.name}", alignment=Qt.AlignCenter))

        self.event_combo = QComboBox()
        self.update_events_combo()

        self.time_combo = QComboBox()
        self.update_times_combo()

        form_widget = QWidget()
        form_layout = QGridLayout()
        form_widget.setLayout(form_layout)

        form_layout.addWidget(QLabel("Select Event:"), 0, 0)
        form_layout.addWidget(self.event_combo, 0, 1)
        form_layout.addWidget(QLabel("Select Time:"), 1, 0)
        form_layout.addWidget(self.time_combo, 1, 1)

        next_btn = QPushButton("Next")
        next_btn.clicked.connect(self.show_seat_selection_page)
        form_layout.addWidget(next_btn, 2, 0, 1, 2)

        back_btn = QPushButton("Back")
        back_btn.clicked.connect(self.show_user_selection_page)
        form_layout.addWidget(back_btn, 3, 0, 1, 2)

        self.main_layout.addWidget(form_widget)
        self.main_layout.addStretch()

    def show_seat_selection_page(self):
        event_id = self.event_combo.currentData()
        if not event_id:
            QMessageBox.critical(self, "Error", "No event selected. Please select an event.")
            return

        event = Event.get(id=event_id)
        if not event:
            QMessageBox.critical(self, "Error", "Invalid event. Please try again.")
            return

        self.current_event_id = event_id
        self.clear_layout(self.main_layout)
        self.main_layout.addWidget(QLabel(f"Reserve Ticket for {event.title}", alignment=Qt.AlignCenter))

        self.seat_input = QLineEdit()
        form_widget = QWidget()
        form_layout = QGridLayout()
        form_widget.setLayout(form_layout)

        form_layout.addWidget(QLabel(f"Seat Number (1-{event.capacity}):"), 0, 0)
        form_layout.addWidget(self.seat_input, 0, 1)

        reserve_btn = QPushButton("Reserve Ticket")
        reserve_btn.clicked.connect(self.reserve_ticket)
        form_layout.addWidget(reserve_btn, 1, 0, 1, 2)

        back_btn = QPushButton("Back")
        back_btn.clicked.connect(lambda: self.show_event_selection_page(self.current_user_id))
        form_layout.addWidget(back_btn, 2, 0, 1, 2)

        self.main_layout.addWidget(form_widget)
        self.main_layout.addStretch()

    def clear_layout(self, layout):
        while layout.count():
            child = layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

    def update_users_list(self):
        self.users_list.clear()
        users = User.filter()
        if not users:
            self.users_list.addItem("No users available")
        for user in users:
            item = QListWidgetItem(f"{user.id}. {user.name} ({user.email})")
            item.setData(Qt.UserRole, user.id)
            self.users_list.addItem(item)

    def update_events_combo(self):
        self.event_combo.clear()
        events = Event.filter()
        if not events:
            self.event_combo.addItem("No events available")
            self.event_combo.setEnabled(False)
        else:
            self.event_combo.setEnabled(True)
            for event in events:
                self.event_combo.addItem(f"{event.id}. {event.title} | {event.date} | {event.time}", event.id)

    def update_times_combo(self):
        self.time_combo.clear()
        times = [f"{hour:02d}:00" for hour in range(8, 23)]
        for time in times:
            self.time_combo.addItem(time)

    def add_new_user(self):
        name = self.name_input.text().strip()
        email = self.email_input.text().strip()
        phone = self.phone_input.text().strip()

        if not is_valid_username(name):
            QMessageBox.critical(self, "Error", "نام نامعتبر است! فقط از حروف استفاده کنید.")
            return
        if not email:
            QMessageBox.critical(self, "Error", "ایمیل نمی‌تواند خالی باشد.")
            return
        if not is_valid_phone(phone):
            QMessageBox.critical(self, "Error", "شماره تلفن نامعتبر است! باید دقیقاً 11 رقم باشد.")
            return

        if not validate_email_format(email):
            QMessageBox.critical(self, "Error", "ایمیل نامعتبر است.")
            return

        if User.get(email=email):
            QMessageBox.critical(self, "Error", "این ایمیل قبلاً ثبت شده است.")
            return

        user = User(name=name, email=email, phone=phone)
        try:
            user.save()
            code = generate_verification_code()
            verification = VerificationCode(user_id=user.id, code=code)
            verification.save()
            QMessageBox.information(self, "Success", "کاربر با موفقیت ثبت شد.")
            self.show_verification_page(user.id, code)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"خطا در ثبت کاربر: {e}")

    def verify_code(self):
        code = self.code_input.text().strip()
        user_id = self.current_user_id
        verification = VerificationCode.get(user_id=user_id, code=code, used=0)

        if not verification:
            QMessageBox.critical(self, "Error", "کد تأیید نامعتبر است یا قبلاً استفاده شده است.")
            return

        expires_at = datetime.fromisoformat(verification.expires_at)
        if datetime.now() > expires_at:
            QMessageBox.critical(self, "Error", "کد تأیید منقضی شده است.")
            return

        verification.used = 1
        verification.save()

        QMessageBox.information(self, "Success", "ایمیل با موفقیت تأیید شد!")
        self.show_event_selection_page(user_id)

    def select_existing_user(self, item):
        user_id = item.data(Qt.UserRole)
        if user_id:
            self.show_event_selection_page(user_id)

    def reserve_ticket(self):
        user_id = self.current_user_id
        event_id = self.current_event_id
        seat = self.seat_input.text().strip()

        user = User.get(id=user_id)
        event = Event.get(id=event_id)

        if not user or not event:
            QMessageBox.critical(self, "Error", "کاربر یا رویداد نامعتبر است.")
            return

        if not is_valid_seat_number(seat, event.capacity):
            QMessageBox.critical(self, "Error", f"شماره صندلی نامعتبر است! باید بین 1 تا {event.capacity} باشد.")
            return

        existing_seat = Ticket.get(event_id=event.id, seat_number=seat)
        if existing_seat:
            QMessageBox.critical(self, "Error", "این صندلی قبلاً رزرو شده است. لطفاً صندلی دیگری انتخاب کنید.")
            return

        ticket = Ticket(user_id=user.id, event_id=event.id, seat_number=seat)
        try:
            ticket.save()
            QMessageBox.information(self, "Success", f"بلیط با موفقیت برای {event.title} رزرو شد!\n\n"
                                                    f"شناسه بلیط: {ticket.id}\n"
                                                    f"کاربر: {user.name}\n"
                                                    f"رویداد: {event.title}\n"
                                                    f"تاریخ: {event.date}\n"
                                                    f"زمان: {event.time}\n"
                                                    f"صندلی: {ticket.seat_number}\n"
                                                    f"تاریخ خرید: {ticket.purchase_date}\n"
                                                    f"وضعیت: {ticket.status}")
            self.show_user_selection_page()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"خطا در رزرو بلیط: {e}")

    def setup_demo(self):
        demo()
        self.update_users_list()
        self.update_events_combo()
        QMessageBox.information(self, "Success", "داده‌های آزمایشی با 40 رویداد با موفقیت اضافه شد.")