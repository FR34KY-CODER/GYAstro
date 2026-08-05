import swisseph as swe
from typing import List, Dict, Any
from .ephemeris import init_swe

# Order of lords for the 8 muhurtas of the day:
# 1st part lord is the day lord.
# Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn (Rahu omitted in 8 parts, 8th is lordless).
DAY_LORDS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]

# Time-based upagraha map to their ruling planets
UPAGRAHA_RULERS = {
    "Kala": "Sun",
    "Paridhi": "Moon", # Often omitted in time-based, wait.
    "Mrityu": "Mars",
    "Ardhaprahara": "Mercury",
    "Yamaghantaka": "Jupiter",
    "Mandi": "Saturn", # Saturn's portion
    "Gulika": "Saturn" # Usually same or slightly different portion
}

def calculate_sun_upagrahas(sun_longitude: float) -> List[Dict[str, Any]]:
    """Calculate mathematically derived Upagrahas based on Sun's longitude."""
    # Dhuma = Sun + 133°20'
    dhuma = (sun_longitude + 133.333333) % 360.0
    
    # Vyatipata = 360 - Dhuma
    vyatipata = (360.0 - dhuma) % 360.0
    
    # Parivesha (Paridhi) = Vyatipata + 180
    parivesha = (vyatipata + 180.0) % 360.0
    
    # Indrachapa = 360 - Parivesha
    indrachapa = (360.0 - parivesha) % 360.0
    
    # Upaketu = Indrachapa + 16°40'
    upaketu = (indrachapa + 16.666667) % 360.0
    
    upagrahas = [
        {"name": "Dhuma", "longitude": dhuma},
        {"name": "Vyatipata", "longitude": vyatipata},
        {"name": "Parivesha", "longitude": parivesha},
        {"name": "Indrachapa", "longitude": indrachapa},
        {"name": "Upaketu", "longitude": upaketu}
    ]
    
    # Add signs
    for u in upagrahas:
        u["sign"] = _get_sign_name(u["longitude"])
        
    return upagrahas

def _get_sign_name(longitude: float) -> str:
    signs = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
    return signs[int(longitude / 30)]

def calculate_time_upagrahas(jd_ut: float, lat: float, lon: float) -> List[Dict[str, Any]]:
    """
    Calculate time-based Upagrahas (Gulika, Mandi, etc.) using 8 parts of day/night.
    We need to find the exact ascendant at the start of the specific lord's portion.
    This requires finding sunrise and sunset for the given day.
    """
    init_swe()
    
    # Get sunrise
    res_rise = swe.rise_trans(jd_ut, swe.SUN, swe.CALC_RISE, (lon, lat, 0.0))
    sunrise_jd = res_rise[1][0] # The JD of sunrise
    
    # Get sunset
    res_set = swe.rise_trans(jd_ut, swe.SUN, swe.CALC_SET, (lon, lat, 0.0))
    sunset_jd = res_set[1][0]
    
    # Get the day of week from sunrise JD
    # Julian day 0 was Monday. jd + 1.5 % 7 gives day of week (0=Sun, 1=Mon, ..., 6=Sat)
    # Alternatively, swe provides day of week.
    weekday = swe.day_of_week(jd_ut) # 0=Monday, 6=Sunday in swisseph.
    # Let's map it to our DAY_LORDS: 0=Mon(Moon), 1=Tue(Mars), 2=Wed(Merc), 3=Thu(Jup), 4=Fri(Ven), 5=Sat(Sat), 6=Sun(Sun)
    
    # We want 0=Sun, 1=Mon, 2=Tue, 3=Wed, 4=Thu, 5=Fri, 6=Sat
    # swe gives 0=Mon, 6=Sun. So (weekday + 1) % 7 will be 0=Tue... let's just explicit map:
    # 0 -> 1 (Moon), 1 -> 2 (Mars), 2 -> 3 (Mercury), 3 -> 4 (Jupiter), 4 -> 5 (Venus), 5 -> 6 (Saturn), 6 -> 0 (Sun)
    day_lord_idx = (weekday + 1) % 7
    if weekday == 6:
        day_lord_idx = 0 # Sunday
        
    is_day_birth = (sunrise_jd <= jd_ut <= sunset_jd)
    
    if is_day_birth:
        total_duration = sunset_jd - sunrise_jd
        part_duration = total_duration / 8.0
        start_time = sunrise_jd
        # Day lords sequence starts from the day lord
        sequence = DAY_LORDS[day_lord_idx:] + DAY_LORDS[:day_lord_idx]
    else:
        # Night birth
        # Need next sunrise
        res_next_rise = swe.rise_trans(sunset_jd + 0.1, swe.SUN, swe.CALC_RISE, (lon, lat, 0.0))
        next_sunrise_jd = res_next_rise[1][0]
        
        total_duration = next_sunrise_jd - sunset_jd
        part_duration = total_duration / 8.0
        start_time = sunset_jd
        
        # Night lords sequence starts from the 5th lord from the day lord
        night_lord_idx = (day_lord_idx + 4) % 7
        sequence = DAY_LORDS[night_lord_idx:] + DAY_LORDS[:night_lord_idx]
        
    upagrahas = []
    
    # We map the portions. The 8th portion is lordless.
    for i, lord in enumerate(sequence):
        # The beginning of the portion
        portion_start_jd = start_time + (i * part_duration)
        
        # Calculate ascendant at this precise time
        cusps, ascmc = swe.houses_ex(portion_start_jd, lat, lon, b'W', swe.FLG_SIDEREAL)
        asc_lon = ascmc[0]
        
        name = None
        for up_name, ruler in UPAGRAHA_RULERS.items():
            if ruler == lord:
                name = up_name
                # Gulika is often considered the start of Saturn's portion, Mandi the middle or end, 
                # but standard Parashari uses the start of Saturn's portion for Gulika/Mandi.
                # We will record them as the same or just label one if requested. Let's record both for now.
                upagrahas.append({
                    "name": up_name,
                    "longitude": asc_lon,
                    "sign": _get_sign_name(asc_lon)
                })
                
    return upagrahas

def calculate_all_upagrahas(jd_ut: float, lat: float, lon: float, sun_longitude: float) -> List[Dict[str, Any]]:
    sun_upa = calculate_sun_upagrahas(sun_longitude)
    time_upa = calculate_time_upagrahas(jd_ut, lat, lon)
    return sun_upa + time_upa
