from sqlalchemy import Column, Integer, String, Date
from database import Base

class Schedule(Base):
    __tablename__ = "schedules"

    schedule_id = Column(Integer, primary_key=True, index=True) # PK
    region_id = Column(Integer, index=True) # FK (Group ID)
    region_name = Column(String)
    subregion = Column(String)
    waste_category = Column(String)
    pickup_day = Column(String)
    pickup_week_pattern = Column(String)
    notes = Column(String, nullable=True)
    start_date = Column(String) # Disimpan string dulu biar mudah, atau pakai Date
    end_date = Column(String)
    language = Column(String)