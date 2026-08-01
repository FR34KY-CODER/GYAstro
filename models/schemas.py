from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import date, time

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

class PlanetaryPositionOut(BaseModel):
    planet_name: str
    longitude: float
    latitude: float
    is_retrograde: bool

class DivisionalChartOut(BaseModel):
    varga_type: str
    positions: Dict[str, Any]  # Could be planet_name -> sign mapping

class ChartResponse(BaseModel):
    id: Optional[int]
    request: ChartRequestIn
    planets: List[PlanetaryPositionOut]
    vargas: List[DivisionalChartOut]
    ashtakavarga: Dict[str, Any]
    status: str
