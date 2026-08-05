from typing import Dict, Any, Tuple
import math

NAKSHATRAS = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashirsha", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
    "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
    "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha",
    "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"
]

# The 9 planet sequence that repeats 3 times for the 27 Nakshatras
LORDS_SEQUENCE = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]

# Mrityu Bhaga (MB) degrees for planets in each sign (0-11)
# Sign order: Aries, Taurus, Gemini, Cancer, Leo, Virgo, Libra, Scorpio, Sagittarius, Capricorn, Aquarius, Pisces
MRITYU_BHAGA = {
    "Sun": [20, 9, 12, 6, 8, 24, 16, 17, 22, 2, 3, 23],
    "Moon": [26, 12, 13, 25, 24, 11, 26, 14, 13, 25, 5, 12],
    "Mars": [19, 28, 25, 23, 29, 28, 14, 21, 2, 15, 11, 6],
    "Mercury": [15, 14, 13, 12, 8, 18, 20, 10, 21, 22, 7, 5],
    "Jupiter": [19, 29, 12, 27, 6, 4, 13, 10, 17, 11, 15, 28],
    "Venus": [28, 15, 11, 17, 10, 13, 4, 6, 27, 12, 29, 19],
    "Saturn": [10, 4, 7, 9, 12, 16, 3, 18, 28, 14, 13, 15],
    "Rahu": [14, 13, 12, 11, 24, 23, 22, 21, 10, 20, 18, 8],
    "Ketu": [8, 18, 20, 10, 21, 22, 23, 24, 11, 12, 13, 14]
}

# Pushkara Bhaga exact degrees for each sign (0-11)
PUSHKARA_BHAGA = [21, 14, 24, 7, 21, 14, 24, 7, 21, 14, 24, 7]

# Visha Ghatis start for each nakshatra (in Ghatis, where 1 Nakshatra = 60 Ghatis)
# We will use this to find the degree range. Visha Ghati typically lasts for 4 ghatis.
VISHA_GHATIS_START = [
    50, 24, 30, 40, 14, 21, 30, 20, 32, 30, 20, 18, 21, 20, 14, 14,
    10, 14, 56, 24, 20, 10, 10, 18, 16, 24, 30
]

def get_nakshatra_info(longitude: float) -> Dict[str, Any]:
    """Calculate Nakshatra, Lord, and Pada based on longitude (0-360)."""
    nak_span = 360 / 27
    pada_span = nak_span / 4
    
    # 0-indexed nakshatra
    nak_index = int(math.floor(longitude / nak_span))
    
    # Ensure index is within 0-26 bounds (e.g. if longitude is exactly 360)
    nak_index = min(max(nak_index, 0), 26)
    
    lord = LORDS_SEQUENCE[nak_index % 9]
    
    # Calculate Pada (1 to 4)
    rem_longitude = longitude % nak_span
    pada = int(math.floor(rem_longitude / pada_span)) + 1
    pada = min(max(pada, 1), 4)
    
    return {
        "name": NAKSHATRAS[nak_index],
        "lord": lord,
        "pada": pada,
        "index": nak_index
    }

def get_special_points(planet_name: str, longitude: float, nak_index: int) -> Dict[str, bool]:
    """Calculate Special Points like Pushkara Bhaga, Mrityu Bhaga, Visha Ghati, Amrit Gati."""
    sign_index = int(math.floor(longitude / 30))
    sign_degree = longitude % 30
    
    is_mrityu = False
    if planet_name in MRITYU_BHAGA:
        mb_deg = MRITYU_BHAGA[planet_name][sign_index]
        # MB is usually considered active within 1 degree orbit
        if abs(sign_degree - mb_deg) <= 1.0:
            is_mrityu = True
            
    is_pushkara = False
    pb_deg = PUSHKARA_BHAGA[sign_index]
    if abs(sign_degree - pb_deg) <= 1.0:
        is_pushkara = True
        
    # Visha Ghati calculation
    # 1 Ghati = 13.333... / 60 degrees. Visha lasts for 4 ghatis.
    ghati_span = (360 / 27) / 60
    visha_start_ghati = VISHA_GHATIS_START[nak_index]
    
    nak_start_long = nak_index * (360 / 27)
    visha_start_long = nak_start_long + (visha_start_ghati - 1) * ghati_span
    visha_end_long = visha_start_long + (4 * ghati_span)
    
    is_visha = (visha_start_long <= longitude <= visha_end_long)
    
    # Amrit Gati is typically defined differently per tradition, 
    # a common one is standard specific ghatis (similar to visha, often ~42nd ghati).
    # For now, we'll set a standard placeholder of the last 4 ghatis of the nakshatra for Amrit as an example,
    # or specific tables if needed. Let's use a simplified version:
    amrit_start_long = nak_start_long + (42 * ghati_span)
    amrit_end_long = amrit_start_long + (4 * ghati_span)
    is_amrit = (amrit_start_long <= longitude <= amrit_end_long)

    return {
        "is_pushkara_bhaga": is_pushkara,
        "is_mrityu_bhaga": is_mrityu,
        "is_visha_ghati": is_visha,
        "is_amrit_gati": is_amrit
    }
