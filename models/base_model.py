import sqlite3
from typing import Type, TypeVar, List, Optional
from contextlib import contextmanager
from datetime import datetime

T = TypeVar('T', bound='BaseModel')

class Field:
    def __init__(self, primary_key=False, unique=False, null=False, default=None):
        self.primary_key = primary_key
        self.unique = unique
        self.null = null
        self.default = default

    def validate(self, value):
        if not self.null and value is None:
            raise ValueError("Field cannot be empty.")
        return True

    def sql_type(self) -> str:
        raise NotImplementedError("Every field must implement this method.")

class IntegerField(Field):
    def sql_type(self) -> str:
        constraints = []
        if self.primary_key:
            constraints.append("PRIMARY KEY AUTOINCREMENT")
        elif not self.null:
            constraints.append("NOT NULL")
        if self.unique:
            constraints.append("UNIQUE")
        if self.default is not None:
            constraints.append(f"DEFAULT {self.default}")
        return "INTEGER " + " ".join(constraints)

class CharField(Field):
    def __init__(self, max_length=255, **kwargs):
        super().__init__(**kwargs)
        self.max_length = max_length

    def validate(self, value):
        super().validate(value)
        if value is None:
            return
        if not isinstance(value, str):
            raise ValueError("Value must be a string.")
        if len(value) > self.max_length:
            raise ValueError(f"Maximum length allowed is {self.max_length} characters")

    def sql_type(self) -> str:
        constraints = []
        if not self.null:
            constraints.append("NOT NULL")
        if self.unique:
            constraints.append("UNIQUE")
        if self.default is not None:
            constraints.append(f"DEFAULT '{self.default}'")
        return f"VARCHAR({self.max_length}) " + " ".join(constraints)

class DateTimeField(Field):
    def sql_type(self) -> str:
        return "TEXT"

    def validate(self, value):
        super().validate(value)
        if value and not isinstance(value, (str, datetime)):
            raise ValueError("The value must be a string or datetime object.")
        return True

class BaseModel:
    _connection = None
    
    @classmethod
    def get_connection(cls):
        if cls._connection is None:
            cls._connection = sqlite3.connect('tickets.db', check_same_thread=False)
            cls._connection.row_factory = sqlite3.Row
        return cls._connection

    @classmethod
    @contextmanager
    def transaction(cls):
        conn = cls.get_connection()
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e

    @classmethod
    def _execute(cls, query: str, params=()) -> sqlite3.Cursor:
        conn = cls.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        return cursor

    @classmethod
    def create_table(cls):
        fields = []
        for name, field in cls.__dict__.items():
            if isinstance(field, Field):
                fields.append(f"{name} {field.sql_type()}")
        query = f"CREATE TABLE IF NOT EXISTS {cls.table_name} ({', '.join(fields)})"
        cls._execute(query)

    @classmethod
    def update_schema(cls):
        conn = cls.get_connection()
        cursor = conn.cursor()
        cursor.execute(f"PRAGMA table_info({cls.table_name})")
        existing_columns = {row['name'] for row in cursor.fetchall()}
        
        for name, field in cls.__dict__.items():
            if isinstance(field, Field) and name not in existing_columns:
                sql_type = field.sql_type().split()[0]
                query = f"ALTER TABLE {cls.table_name} ADD COLUMN {name} {sql_type}"
                try:
                    cursor.execute(query)
                    conn.commit()
                except sqlite3.OperationalError as e:
                    print(f"Error updating schema for {cls.table_name}.{name}: {e}")

    def __init__(self, **kwargs):
        for name, field in self.__class__.__dict__.items():
            if isinstance(field, Field):
                value = kwargs.get(name, field.default() if callable(field.default) else field.default)
                setattr(self, name, value)

    def save(self):
        for name, field in self.__class__.__dict__.items():
            if isinstance(field, Field) and not field.primary_key:
                value = getattr(self, name, field.default)
                if value is None and not field.null:
                    raise ValueError(f"Field {name} cannot be empty")
                field.validate(value)

        if getattr(self, 'id', None) is None:
            self._insert()
        else:
            self._update()
        
        conn = self.get_connection()
        conn.commit()

    def _insert(self):
        fields = []
        placeholders = []
        values = []

        for name, field in self.__class__.__dict__.items():
            if isinstance(field, Field) and not field.primary_key:
                fields.append(name)
                placeholders.append("?")
                values.append(getattr(self, name, field.default))

        query = f"""
        INSERT INTO {self.table_name} ({', '.join(fields)})
        VALUES ({', '.join(placeholders)})
        """
        cursor = self._execute(query, tuple(values))
        self.id = cursor.lastrowid

    def _update(self):
        updates = []
        values = []

        for name, field in self.__class__.__dict__.items():
            if isinstance(field, Field) and not field.primary_key:
                updates.append(f"{name} = ?")
                values.append(getattr(self, name, field.default))

        query = f"""
        UPDATE {self.table_name}
        SET {', '.join(updates)}
        WHERE id = ?
        """
        values.append(self.id)
        self._execute(query, tuple(values))

    @classmethod
    def get(cls: Type[T], **filters) -> Optional[T]:
        where = " AND ".join(f"{k} = ?" for k in filters.keys())
        query = f"SELECT * FROM {cls.table_name} WHERE {where} LIMIT 1"
        cursor = cls._execute(query, tuple(filters.values()))
        row = cursor.fetchone()
        return cls._row_to_instance(row) if row else None

    @classmethod
    def filter(cls: Type[T], **filters) -> List[T]:
        where = " AND ".join(f"{k} = ?" for k in filters.keys()) if filters else "1=1"
        query = f"SELECT * FROM {cls.table_name} WHERE {where}"
        cursor = cls._execute(query, tuple(filters.values()))
        return [cls._row_to_instance(row) for row in cursor.fetchall()]

    @classmethod
    def _row_to_instance(cls, row) -> T:
        instance = cls()
        for key in row.keys():
            setattr(instance, key, row[key])
        return instance

    def delete(self):
        if hasattr(self, 'id'):
            query = f"DELETE FROM {self.table_name} WHERE id = ?"
            self._execute(query, (self.id,))