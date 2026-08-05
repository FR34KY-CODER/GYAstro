import swisseph as swe
from math import floor
from typing import Dict, List, Tuple
from .ephemeris import get_julian_day, init_swe
from .nakshatras import get_nakshatra_info, get_special_points

PLANET_MAP = {
    "Sun": swe.SUN,
    "Moon": swe.MOON,
    "Mars": swe.MARS,
    "Mercury": swe.MERCURY,
    "Jupiter": swe.JUPITER,
    "Venus": swe.VENUS,
    "Saturn": swe.SATURN,
    "Rahu": swe.MEAN_NODE, # Usually Mean Node for Rahu
}

def calculate_planets(jd: float) -> List[Dict[str, float]]:
    """
    Calculate sidereal planetary longitudes and retrograde status.
    """
    init_swe()
    results = []
    # FLG_SIDEREAL applies the ayanamsa set previously
    # FLG_SPEED calculates speeds (used to check if retrograde)
    flag = swe.FLG_SIDEREAL | swe.FLG_SPEED
    
    for name, swe_id in PLANET_MAP.items():
        res, ret = swe.calc_ut(jd, swe_id, flag)
        longitude = res[0]
        latitude = res[1]
        speed = res[3]
        is_retrograde = speed < 0
        
        nak_info = get_nakshatra_info(longitude)
        sp_points = get_special_points(name, longitude, nak_info["index"])
        
        results.append({
            "planet_name": name,
            "longitude": longitude,
            "latitude": latitude,
            "is_retrograde": is_retrograde,
            "nakshatra_info": nak_info,
            "special_points": sp_points
        })
    
    # Ketu is exactly 180 degrees from Rahu
    rahu_lon = next(p["longitude"] for p in results if p["planet_name"] == "Rahu")
    rahu_lat = next(p["latitude"] for p in results if p["planet_name"] == "Rahu")
    ketu_lon = (rahu_lon + 180.0) % 360.0
    ketu_lat = -rahu_lat # Latitude is diametrically opposite
    
    ketu_nak = get_nakshatra_info(ketu_lon)
    ketu_sp = get_special_points("Ketu", ketu_lon, ketu_nak["index"])
    
    results.append({
        "planet_name": "Ketu",
        "longitude": ketu_lon,
        "latitude": ketu_lat,
        "is_retrograde": True, # Nodes are always considered retrograde in standard astrology
        "nakshatra_info": ketu_nak,
        "special_points": ketu_sp
    })
    
    return results

def calculate_houses(jd: float, lat: float, lon: float) -> Tuple[float, List[float]]:
    """
    Calculate the Ascendant and Whole Sign house cusps.
    Returns (Ascendant_Longitude, List_of_12_House_Cusps).
    """
    init_swe()
    # Use 'W' for Whole Sign / Equal House systems
    # For Whole sign, the 1st house starts at the 0 degrees of the Ascendant's sign.
    # swisseph supports 'W' (Whole sign) or 'E' (Equal). We will use 'W'.
    # Note: 'W' in swisseph returns cusps starting from the 0 degree of the ascendant's sign.
    
    cusps, ascmc = swe.houses_ex(jd, lat, lon, b'W', swe.FLG_SIDEREAL)
    
    ascendant_lon = ascmc[0] # Ascendant is the 1st element of ascmc
    
    # cusps in pyswisseph is a tuple with 13 elements (index 0 is empty, 1-12 are the cusps)
    house_cusps = list(cusps[1:13])
    
    return ascendant_lon, house_cusps
