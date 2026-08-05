import math
from typing import Dict
from .dignity import calculate_dignities
SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", 
         "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]

def get_sign_name(sign_index: int) -> str:
    return SIGNS[sign_index % 12]

def d1_rasi(longitude: float) -> str:
    """Rasi chart (D1)"""
    sign_idx = int(longitude // 30)
    return get_sign_name(sign_idx)

def d2_hora(longitude: float) -> str:
    """Hora chart (D2)
    In odd signs: 0-15 degrees = Sun (Leo), 15-30 degrees = Moon (Cancer)
    In even signs: 0-15 degrees = Moon (Cancer), 15-30 degrees = Sun (Leo)
    """
    sign_idx = int(longitude // 30)
    degree_in_sign = longitude % 30
    is_odd_sign = (sign_idx % 2 == 0) # 0 is Aries (odd), 1 is Taurus (even)
    
    first_half = degree_in_sign < 15.0
    
    if is_odd_sign:
        return "Leo" if first_half else "Cancer"
    else:
        return "Cancer" if first_half else "Leo"

def d3_drekkana(longitude: float) -> str:
    """Drekkana chart (D3)
    1st part (0-10): Same sign
    2nd part (10-20): 5th from it
    3rd part (20-30): 9th from it
    """
    sign_idx = int(longitude // 30)
    part = int((longitude % 30) // 10)
    
    if part == 0:
        res_idx = sign_idx
    elif part == 1:
        res_idx = sign_idx + 4
    else:
        res_idx = sign_idx + 8
        
    return get_sign_name(res_idx)

def d4_chaturthamsha(longitude: float) -> str:
    """Chaturthamsha (D4)
    Parts of 7.5 degrees:
    1st: Same sign
    2nd: 4th from it
    3rd: 7th from it
    4th: 10th from it
    """
    sign_idx = int(longitude // 30)
    part = int((longitude % 30) // 7.5)
    
    res_idx = sign_idx + (part * 3)
    return get_sign_name(res_idx)

def d7_saptamsha(longitude: float) -> str:
    """Saptamsha (D7)
    Parts of 30/7 (approx 4.28 degrees).
    If odd sign: starts from same sign.
    If even sign: starts from 7th sign.
    """
    sign_idx = int(longitude // 30)
    part = int((longitude % 30) / (30.0 / 7.0))
    is_odd_sign = (sign_idx % 2 == 0)
    
    if is_odd_sign:
        res_idx = sign_idx + part
    else:
        res_idx = sign_idx + 6 + part
        
    return get_sign_name(res_idx)

def d9_navamsha(longitude: float) -> str:
    """Navamsha (D9)
    Parts of 30/9 (3.333 degrees).
    Fire signs start from Aries.
    Earth signs start from Capricorn.
    Air signs start from Libra.
    Water signs start from Cancer.
    """
    sign_idx = int(longitude // 30)
    part = int((longitude % 30) / (30.0 / 9.0))
    
    element = sign_idx % 4 # 0:Fire, 1:Earth, 2:Air, 3:Water
    
    start_idx_map = {0: 0, 1: 9, 2: 6, 3: 3}
    start_idx = start_idx_map[element]
    
    res_idx = start_idx + part
    return get_sign_name(res_idx)

def d10_dashamsha(longitude: float) -> str:
    """Dashamsha (D10)
    Parts of 3 degrees.
    Odd sign starts from same sign.
    Even sign starts from 9th sign.
    """
    sign_idx = int(longitude // 30)
    part = int((longitude % 30) // 3)
    is_odd_sign = (sign_idx % 2 == 0)
    
    if is_odd_sign:
        res_idx = sign_idx + part
    else:
        res_idx = sign_idx + 8 + part
        
    return get_sign_name(res_idx)

def d12_dwadashamsha(longitude: float) -> str:
    """Dwadashamsha (D12)
    Parts of 2.5 degrees.
    Starts from same sign.
    """
    sign_idx = int(longitude // 30)
    part = int((longitude % 30) // 2.5)
    
    res_idx = sign_idx + part
    return get_sign_name(res_idx)

def d16_shodashamsha(longitude: float) -> str:
    """Shodashamsha (D16)
    Parts of 30/16 degrees.
    Aries, Leo, Sagittarius (Fire) start from Aries.
    Taurus, Virgo, Capricorn (Earth) start from Leo.
    Gemini, Libra, Aquarius (Air) start from Sagittarius.
    Cancer, Scorpio, Pisces (Water) start from Aries. (Note: Wait, standard rule: Moveable starts from Aries, Fixed starts from Leo, Dual starts from Sagittarius... let's stick to standard rule)
    """
    sign_idx = int(longitude // 30)
    part = int((longitude % 30) / (30.0 / 16.0))
    
    modality = sign_idx % 3 # 0:Moveable(Aries,Cancer,Libra,Capricorn), 1:Fixed, 2:Dual
    # Standard Parasara rule for D16:
    # Aries, Leo, Sagittarius -> Aries
    # Taurus, Virgo, Capricorn -> Leo
    # Gemini, Libra, Aquarius -> Sagittarius
    # Cancer, Scorpio, Pisces -> Scorpio
    # Let's use simple logic: Element based or Triplicity based.
    # We will use the common Parasara rule: Moveable (1,4,7,10) starts from Aries, Fixed starts from Leo, Dual starts from Sag.
    start_idx_map = {0: 0, 1: 4, 2: 8} 
    start_idx = start_idx_map[modality]
    
    res_idx = start_idx + part
    return get_sign_name(res_idx)

def generate_all_vargas(planets_data: list) -> list:
    """Generate D1 through D16 charts for all given planets + ascendant."""
    vargas_list = [
        ("D1", d1_rasi),
        ("D2", d2_hora),
        ("D3", d3_drekkana),
        ("D4", d4_chaturthamsha),
        ("D7", d7_saptamsha),
        ("D9", d9_navamsha),
        ("D10", d10_dashamsha),
        ("D12", d12_dwadashamsha),
        ("D16", d16_shodashamsha)
    ]
    
    results = []
    
    for varga_name, func in vargas_list:
        positions = {}
        for p in planets_data:
            name = p.get("planet_name") or p.get("name")
            lon = p["longitude"]
            positions[name] = func(lon)
            
        dignities = calculate_dignities(positions)
        
        results.append({
            "varga_type": varga_name,
            "positions": positions,
            "dignities": dignities
        })
        
    return results
