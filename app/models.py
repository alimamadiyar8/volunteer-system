from sqlalchemy import Column, Date, Float, ForeignKey, Integer, String, UniqueConstraint

from app.db import Base


class Volunteer(Base):
    __tablename__ = "volunteers"
    id = Column(Integer, primary_key=True)
    full_name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)


class Event(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    date = Column(Date, nullable=False)
    max_volunteers = Column(Integer, nullable=False)


class Assignment(Base):
    __tablename__ = "assignments"
    id = Column(Integer, primary_key=True)
    volunteer_id = Column(Integer, ForeignKey("volunteers.id"), nullable=False)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    hours = Column(Float, default=0, nullable=False)
    __table_args__ = (UniqueConstraint("volunteer_id", "event_id", name="uq_vol_event"),)
