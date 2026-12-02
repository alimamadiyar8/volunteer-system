import logging
from contextlib import asynccontextmanager
from datetime import date

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import func, text
from sqlalchemy.orm import Session

from app.db import Base, engine, get_db
from app.models import Assignment, Event, Volunteer

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger("volunteer")


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    logger.info("Application started, tables are ready")
    yield


app = FastAPI(title="Volunteer Coordination System", lifespan=lifespan)


class VolunteerIn(BaseModel):
    full_name: str = Field(min_length=1)
    email: str = Field(min_length=3)


class EventIn(BaseModel):
    title: str = Field(min_length=1)
    date: date
    max_volunteers: int = Field(gt=0)


class AssignIn(BaseModel):
    volunteer_id: int


class HoursIn(BaseModel):
    hours: float = Field(gt=0)


@app.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        logger.error("Health check failed: database unavailable")
        raise HTTPException(status_code=503, detail="database unavailable")
    return {"status": "ok"}


@app.post("/volunteers", status_code=201)
def create_volunteer(data: VolunteerIn, db: Session = Depends(get_db)):
    if db.query(Volunteer).filter_by(email=data.email).first():
        raise HTTPException(status_code=409, detail="email already exists")
    v = Volunteer(full_name=data.full_name, email=data.email)
    db.add(v)
    db.commit()
    db.refresh(v)
    logger.info("Volunteer %s created", v.id)
    return {"id": v.id, "full_name": v.full_name, "email": v.email}


@app.get("/volunteers")
def list_volunteers(db: Session = Depends(get_db)):
    return [
        {"id": v.id, "full_name": v.full_name, "email": v.email}
        for v in db.query(Volunteer).all()
    ]


@app.post("/events", status_code=201)
def create_event(data: EventIn, db: Session = Depends(get_db)):
    e = Event(title=data.title, date=data.date, max_volunteers=data.max_volunteers)
    db.add(e)
    db.commit()
    db.refresh(e)
    logger.info("Event %s created", e.id)
    return {"id": e.id, "title": e.title, "date": str(e.date),
            "max_volunteers": e.max_volunteers}


@app.get("/events")
def list_events(db: Session = Depends(get_db)):
    return [
        {"id": e.id, "title": e.title, "date": str(e.date),
         "max_volunteers": e.max_volunteers}
        for e in db.query(Event).all()
    ]


@app.post("/events/{event_id}/assign", status_code=201)
def assign(event_id: int, data: AssignIn, db: Session = Depends(get_db)):
    event = db.get(Event, event_id)
    volunteer = db.get(Volunteer, data.volunteer_id)
    if not event or not volunteer:
        raise HTTPException(status_code=404, detail="event or volunteer not found")

    exists = db.query(Assignment).filter_by(
        volunteer_id=data.volunteer_id, event_id=event_id).first()
    if exists:
        logger.warning("Duplicate assignment: volunteer %s event %s",
                       data.volunteer_id, event_id)
        raise HTTPException(status_code=409, detail="already assigned")

    count = db.query(Assignment).filter_by(event_id=event_id).count()
    if count >= event.max_volunteers:
        logger.error("Event %s is full", event_id)
        raise HTTPException(status_code=400, detail="event is full")

    a = Assignment(volunteer_id=data.volunteer_id, event_id=event_id)
    db.add(a)
    db.commit()
    db.refresh(a)
    logger.info("Volunteer %s assigned to event %s", data.volunteer_id, event_id)
    return {"id": a.id, "volunteer_id": a.volunteer_id,
            "event_id": a.event_id, "hours": a.hours}


@app.post("/assignments/{assignment_id}/hours")
def add_hours(assignment_id: int, data: HoursIn, db: Session = Depends(get_db)):
    a = db.get(Assignment, assignment_id)
    if not a:
        raise HTTPException(status_code=404, detail="assignment not found")
    a.hours += data.hours
    db.commit()
    logger.info("Added %s hours to assignment %s", data.hours, assignment_id)
    return {"id": a.id, "hours": a.hours}


@app.get("/volunteers/{volunteer_id}/hours")
def total_hours(volunteer_id: int, db: Session = Depends(get_db)):
    if not db.get(Volunteer, volunteer_id):
        raise HTTPException(status_code=404, detail="volunteer not found")
    total = db.query(func.coalesce(func.sum(Assignment.hours), 0)).filter(
        Assignment.volunteer_id == volunteer_id).scalar()
    return {"volunteer_id": volunteer_id, "total_hours": float(total)}
