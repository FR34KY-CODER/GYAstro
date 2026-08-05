from datetime import date, time, datetime
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
class ChartRequestIn(BaseModel):
    name: Optional[str] = Field(default="xyz", description="Identifier for the chart")
    year: int = Field(default=1973, ge=-5000, le=5000)
    month: int = Field(default=10, ge=1, le=12)
    day: int = Field(default=16, ge=1, le=31)
    hour: int = Field(default=18, ge=0, le=23)
    minute: int = Field(default=35, ge=0, le=59)
    second: int = Field(default=0, ge=0, le=59)
    latitude: float = Field(default=27.5609, ge=-90.0, le=90.0)
    longitude: float = Field(default=76.6250, ge=-180.0, le=180.0)
    utc_offset: float = Field(default=5.5, ge=-12.0, le=14.0, description="UTC Offset in hours")

class NakshatraInfo(BaseModel):
    name: str
    lord: str
    pada: int

class SpecialPoints(BaseModel):
    is_pushkara_bhaga: bool
    is_mrityu_bhaga: bool
    is_visha_ghati: bool
    is_amrit_gati: bool

class PlanetaryPositionOut(BaseModel):
    planet_name: str
    longitude: float
    latitude: float
    is_retrograde: bool
    nakshatra_info: Optional[NakshatraInfo] = None
    special_points: Optional[SpecialPoints] = None

class DivisionalChartOut(BaseModel):
    varga_type: str
    positions: Dict[str, Any]  # Planet -> Sign map
    dignities: Optional[Dict[str, str]] = None # Planet -> Dignity map

class DashaPeriodOut(BaseModel):
    level: str # 'MD', 'AD', 'PD'
    lord: str
    start_date: datetime
    end_date: datetime

class UpagrahaOut(BaseModel):
    name: str
    longitude: float
    sign: str

class ChartResponse(BaseModel):
    id: Optional[int]
    request: ChartRequestIn
    planets: List[PlanetaryPositionOut]
    vargas: List[DivisionalChartOut]
    ashtakavarga: Dict[str, Any]
    dasha_periods: Optional[List[DashaPeriodOut]] = None
    upagrahas: Optional[List[UpagrahaOut]] = None
    status: str
