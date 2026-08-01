import os
import swisseph as swe

# Path to ephemeris files
EPHE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ephe")

def init_swe():
    """Initializes Swiss Ephemeris configuration. Must be called per-thread if thread-local state is lost."""
    swe.set_ephe_path(EPHE_DIR)
    swe.set_sid_mode(swe.SIDM_LAHIRI)

# Initialize on module load just in case
init_swe()

def get_julian_day(year: int, month: int, day: int, hour: int, minute: int, second: int, utc_offset: float) -> float:
    """
    Calculate the Julian Day number from local time and UTC offset.
    utc_offset is added/subtracted to get exact UTC time.
    """
    # Decimal hour
    dec_hour = hour + (minute / 60.0) + (second / 3600.0)
    
    # Adjust for UTC offset
    utc_hour = dec_hour - utc_offset
    
    # Ensure swe is initialized (useful if running in threadpools)
    init_swe()
    
    jd = swe.julday(year, month, day, utc_hour, swe.GREG_CAL)
    return jd
