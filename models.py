from sqlalchemy import Column, Float, Index, Integer, Text, text
from sqlalchemy.orm import declarative_base


Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    yandex_id = Column(Text, primary_key=True)
    name = Column(Text)
    avatar = Column(Text)
    charges = Column(Float, default=15.0, server_default=text("15"))
    last_update = Column(Text)
    last_seen = Column(Text)

    __table_args__ = (Index("idx_users_last_seen", "last_seen"),)


class Pixel(Base):
    __tablename__ = "pixels"

    x = Column(Integer, primary_key=True)
    y = Column(Integer, primary_key=True)
    color = Column(Text)
    author = Column(Text)
    author_id = Column(Text)

    __table_args__ = (Index("idx_pixels_author_id", "author_id"),)


class Event(Base):
    __tablename__ = "events"
    __table_args__ = {"sqlite_autoincrement": True}

    id = Column(Integer, primary_key=True, autoincrement=True)
    text = Column(Text)
    color = Column(Text)
    time_str = Column(Text)
