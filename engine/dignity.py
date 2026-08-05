from typing import Dict, List, Any

SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]

EXALTATION = {
    "Sun": "Aries", "Moon": "Taurus", "Mars": "Capricorn", "Mercury": "Virgo",
    "Jupiter": "Cancer", "Venus": "Pisces", "Saturn": "Libra", "Rahu": "Taurus", "Ketu": "Scorpio"
}

DEBILITATION = {
    "Sun": "Libra", "Moon": "Scorpio", "Mars": "Cancer", "Mercury": "Pisces",
    "Jupiter": "Capricorn", "Venus": "Virgo", "Saturn": "Aries", "Rahu": "Scorpio", "Ketu": "Taurus"
}

OWN_SIGNS = {
    "Sun": ["Leo"], "Moon": ["Cancer"], "Mars": ["Aries", "Scorpio"],
    "Mercury": ["Gemini", "Virgo"], "Jupiter": ["Sagittarius", "Pisces"],
    "Venus": ["Taurus", "Libra"], "Saturn": ["Capricorn", "Aquarius"],
    "Rahu": ["Aquarius"], "Ketu": ["Scorpio"]
}

MOOLATRIKONA = {
    "Sun": "Leo", "Moon": "Taurus", "Mars": "Aries", "Mercury": "Virgo",
    "Jupiter": "Sagittarius", "Venus": "Libra", "Saturn": "Aquarius"
}

# Naisargika Maitri (Natural Friendship)
# 1 = Friend, 0 = Neutral, -1 = Enemy
NATURAL_FRIENDS = {
    "Sun": {"Moon": 1, "Mars": 1, "Mercury": 0, "Jupiter": 1, "Venus": -1, "Saturn": -1, "Rahu": -1, "Ketu": -1},
    "Moon": {"Sun": 1, "Mars": 0, "Mercury": 1, "Jupiter": 0, "Venus": 0, "Saturn": 0, "Rahu": -1, "Ketu": -1},
    "Mars": {"Sun": 1, "Moon": 1, "Mercury": -1, "Jupiter": 1, "Venus": 0, "Saturn": 0, "Rahu": -1, "Ketu": 1},
    "Mercury": {"Sun": 1, "Moon": -1, "Mars": 0, "Jupiter": 0, "Venus": 1, "Saturn": 0, "Rahu": 0, "Ketu": 0},
    "Jupiter": {"Sun": 1, "Moon": 1, "Mars": 1, "Mercury": -1, "Venus": -1, "Saturn": 0, "Rahu": 0, "Ketu": 0},
    "Venus": {"Sun": -1, "Moon": -1, "Mars": 0, "Mercury": 1, "Jupiter": 0, "Saturn": 1, "Rahu": 1, "Ketu": 1},
    "Saturn": {"Sun": -1, "Moon": -1, "Mars": -1, "Mercury": 1, "Jupiter": 0, "Venus": 1, "Rahu": 1, "Ketu": 1},
    "Rahu": {"Sun": -1, "Moon": -1, "Mars": -1, "Mercury": 0, "Jupiter": 1, "Venus": 1, "Saturn": 1, "Ketu": 0},
    "Ketu": {"Sun": -1, "Moon": -1, "Mars": 1, "Mercury": 0, "Jupiter": 0, "Venus": 1, "Saturn": 1, "Rahu": 0}
}

def get_sign_index(sign_name: str) -> int:
    return SIGNS.index(sign_name)

def calculate_dignities(varga_positions: Dict[str, str]) -> Dict[str, str]:
    """
    Calculate dignity for all planets in a specific varga.
    varga_positions is a map of planet_name -> sign_name.
    """
    dignities = {}
    
    # Pre-calculate sign indices for quick distance math
    pos_indices = {p: get_sign_index(s) for p, s in varga_positions.items() if p in EXALTATION}
    
    for planet, sign in pos_indices.items():
        sign_name = SIGNS[sign]
        
        # 1. Check intrinsic dignities
        if EXALTATION.get(planet) == sign_name:
            dignities[planet] = "Uccha"
            continue
        if DEBILITATION.get(planet) == sign_name:
            dignities[planet] = "Neecha"
            continue
        if MOOLATRIKONA.get(planet) == sign_name:
            dignities[planet] = "Moolatrikona"
            continue
        if sign_name in OWN_SIGNS.get(planet, []):
            dignities[planet] = "Swa"
            continue
            
        # 2. If not intrinsic, calculate Compound Friendship (Panchadha Maitri)
        # Find the lord of the sign
        lord = None
        for p_name, signs in OWN_SIGNS.items():
            if sign_name in signs:
                # Use standard planets for lordship (ignore Rahu/Ketu ownership for friendship)
                if p_name not in ["Rahu", "Ketu"]:
                    lord = p_name
                    break
                    
        if not lord or lord == planet:
            # Fallback if somehow lord is self (handled by Swa above) or not found
            dignities[planet] = "Swa"
            continue
            
        # Natural Friendship (Naisargika)
        nat = NATURAL_FRIENDS[planet].get(lord, 0)
        
        # Temporary Friendship (Tatkalika)
        # 2nd, 3rd, 4th, 10th, 11th, 12th are friends (+1)
        # 1st, 5th, 6th, 7th, 8th, 9th are enemies (-1)
        lord_sign = pos_indices.get(lord)
        if lord_sign is None:
            # If lord is not in the chart (e.g. some partial charts), default to natural
            tat = 0
        else:
            # Distance from planet to lord
            # 1-indexed distance: if they are in same sign, distance = 1
            dist = ((lord_sign - sign) % 12) + 1
            if dist in [2, 3, 4, 10, 11, 12]:
                tat = 1
            else:
                tat = -1
                
        # Compound Friendship
        compound = nat + tat
        
        if compound == 2:
            dignities[planet] = "Adhi Mitra"
        elif compound == 1:
            dignities[planet] = "Mitra"
        elif compound == 0:
            dignities[planet] = "Sama"
        elif compound == -1:
            dignities[planet] = "Shatru"
        else: # -2
            dignities[planet] = "Adhi Shatru"
            
    return dignities
