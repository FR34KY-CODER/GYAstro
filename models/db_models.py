from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, Enum, JSON, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
import enum

Base = declarative_base()

class ChartStatus(enum.Enum):
    PENDING = "PENDING"
    PROCESSED = "PROCESSED"
    FAILED = "FAILED"

class ChartRequest(Base):
    __tablename__ = "chart_requests"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, default="Unknown")
    year = Column(Integer, nullable=False)
    month = Column(Integer, nullable=False)
    day = Column(Integer, nullable=False)
    hour = Column(Integer, nullable=False)
    minute = Column(Integer, nullable=False)
    second = Column(Integer, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    utc_offset = Column(Float, nullable=False)
    
    status = Column(Enum(ChartStatus), default=ChartStatus.PENDING)
    
    planets = relationship("PlanetaryPosition", back_populates="chart", cascade="all, delete-orphan")
    vargas = relationship("DivisionalChart", back_populates="chart", cascade="all, delete-orphan")
    dashas = relationship("DashaPeriod", back_populates="chart", cascade="all, delete-orphan")
    upagrahas = relationship("Upagraha", back_populates="chart", cascade="all, delete-orphan")

class PlanetaryPosition(Base):
    __tablename__ = "planetary_positions"
    
    id = Column(Integer, primary_key=True, index=True)
    chart_id = Column(Integer, ForeignKey("chart_requests.id"), nullable=False)
    planet_name = Column(String, nullable=False)
    longitude = Column(Float, nullable=False)
    latitude = Column(Float, nullable=False, default=0.0)
    is_retrograde = Column(Boolean, default=False)
    
    nakshatra_info = Column(JSON, nullable=True) # {name: str, lord: str, pada: int}
    special_points = Column(JSON, nullable=True) # {is_pushkara_bhaga: bool, ...}
    
    chart = relationship("ChartRequest", back_populates="planets")

class DivisionalChart(Base):
    __tablename__ = "divisional_charts"
    
    id = Column(Integer, primary_key=True, index=True)
    chart_id = Column(Integer, ForeignKey("chart_requests.id"), nullable=False)
    varga_type = Column(String, nullable=False) # e.g., "D1", "D9"
    positions = Column(JSON, nullable=False) # Planet -> Sign map
    dignities = Column(JSON, nullable=True) # Planet -> Dignity map
    
    chart = relationship("ChartRequest", back_populates="vargas")

class DashaPeriod(Base):
    __tablename__ = "dasha_periods"
    
    id = Column(Integer, primary_key=True, index=True)
    chart_id = Column(Integer, ForeignKey("chart_requests.id"), nullable=False)
    level = Column(String, nullable=False) # 'MD', 'AD', 'PD'
    lord = Column(String, nullable=False)
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    
    chart = relationship("ChartRequest", back_populates="dashas")

class Upagraha(Base):
    __tablename__ = "upagrahas"
    
    id = Column(Integer, primary_key=True, index=True)
    chart_id = Column(Integer, ForeignKey("chart_requests.id"), nullable=False)
    name = Column(String, nullable=False)
    longitude = Column(Float, nullable=False)
    sign = Column(String, nullable=False)
    
    chart = relationship("ChartRequest", back_populates="upagrahas")
