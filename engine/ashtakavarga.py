from typing import Dict, List, Any

# True Ashtakavarga calculation involves checking the position of every planet
# relative to every other planet and the ascendant.
# For Phase 1, we establish the deterministic interface and structure.
# The full Bindu tables (337 points) can be implemented in this structure.

from utils.ashtakavarga_tables import ASHTAKAVARGA_RULES

def calculate_bav(planets_data: List[Dict[str, Any]], ascendant_lon: float) -> Dict[str, List[int]]:
    """
    Calculate Bhinnashtakavarga (BAV) for Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn.
    Returns a dict mapping planet name to a list of 12 integers (bindus per house, starting from Aries).
    """
    # 1. Map all bodies to their sign index (0=Aries, 1=Taurus, ... 11=Pisces)
    # Longitude is sidereal.
    positions_idx = {}
    for p in planets_data:
        positions_idx[p["planet_name"]] = int(p["longitude"] // 30)
    
    positions_idx["Ascendant"] = int(ascendant_lon // 30)
    
    bav_results = {p: [0]*12 for p in ASHTAKAVARGA_RULES.keys()}
    
    # 2. Distribute bindus according to Parasara rules
    for target_planet, rules_for_planet in ASHTAKAVARGA_RULES.items():
        for source_body, relative_houses in rules_for_planet.items():
            source_sign_idx = positions_idx[source_body]
            
            for house_offset in relative_houses:
                # house_offset is 1-indexed. 1st house is the same sign.
                target_sign_idx = (source_sign_idx + house_offset - 1) % 12
                bav_results[target_planet][target_sign_idx] += 1
                
    return bav_results

def calculate_sav(bav_data: Dict[str, List[int]]) -> List[int]:
    """
    Calculate Sarvashtakavarga (SAV) by summing the BAVs of all 7 planets for each house.
    Returns a list of 12 integers representing total bindus per house (starting from Aries).
    """
    sav = [0] * 12
    for planet, bindus in bav_data.items():
        for i in range(12):
            sav[i] += bindus[i]
    return sav

def calculate_ashtakavarga(planets_data: List[Dict[str, Any]], ascendant_lon: float) -> Dict[str, Any]:
    bav = calculate_bav(planets_data, ascendant_lon)
    sav = calculate_sav(bav)
    
    return {
        "BAV": bav,
        "SAV": sav
    }
