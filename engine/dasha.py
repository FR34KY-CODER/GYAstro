from typing import List, Dict, Any
import math
from datetime import datetime, timedelta

# Total 120 years
VIMSHOTTARI_YEARS = {
    "Ketu": 7,
    "Venus": 20,
    "Sun": 6,
    "Moon": 10,
    "Mars": 7,
    "Rahu": 18,
    "Jupiter": 16,
    "Saturn": 19,
    "Mercury": 17
}

LORDS_SEQUENCE = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]
NAK_SPAN = 360 / 27 # 13.333333 degrees

DAYS_IN_YEAR = 365.2425

def get_dasha_sequence_from(start_lord: str) -> List[str]:
    start_index = LORDS_SEQUENCE.index(start_lord)
    return LORDS_SEQUENCE[start_index:] + LORDS_SEQUENCE[:start_index]

def calculate_vimshottari_dasha(moon_longitude: float, birth_date: datetime, levels: int = 3) -> List[Dict[str, Any]]:
    """
    Calculate Vimshottari Dasha (Mahadasha, Antardasha, Pratyantardasha).
    Levels: 1 = MD only, 2 = MD + AD, 3 = MD + AD + PD.
    Returns a flat list of Dasha periods with their start/end dates.
    """
    nak_index = int(math.floor(moon_longitude / NAK_SPAN))
    nak_index = min(max(nak_index, 0), 26)
    
    first_lord = LORDS_SEQUENCE[nak_index % 9]
    
    # Calculate balance of dasha at birth
    passed_longitude = moon_longitude % NAK_SPAN
    remaining_longitude = NAK_SPAN - passed_longitude
    balance_fraction = remaining_longitude / NAK_SPAN
    
    first_lord_total_years = VIMSHOTTARI_YEARS[first_lord]
    balance_years = balance_fraction * first_lord_total_years
    
    md_sequence = get_dasha_sequence_from(first_lord)
    
    results = []
    
    current_date = birth_date
    
    # We will only generate 1 full cycle of 120 years
    for i, md_lord in enumerate(md_sequence):
        # Determine MD span
        if i == 0:
            md_years = balance_years
        else:
            md_years = VIMSHOTTARI_YEARS[md_lord]
            
        md_start = current_date
        md_end = md_start + timedelta(days=md_years * DAYS_IN_YEAR)
        
        results.append({
            "level": "MD",
            "lord": md_lord,
            "start_date": md_start,
            "end_date": md_end
        })
        
        if levels >= 2:
            # Generate ADs
            ad_sequence = get_dasha_sequence_from(md_lord)
            ad_current_date = md_start
            
            for j, ad_lord in enumerate(ad_sequence):
                # AD span = MD Total Years * AD Total Years / 120
                ad_years = (VIMSHOTTARI_YEARS[md_lord] * VIMSHOTTARI_YEARS[ad_lord]) / 120.0
                
                # If this is the very first MD, we need to adjust the ADs that happened before birth.
                # Actually, standard astrological practice is to skip ADs/PDs that finished before birth,
                # or just generate the remaining portion of the AD.
                # To simplify: we calculate full AD spans and just cap the start date to birth_date.
                
                ad_start = ad_current_date
                ad_end = ad_start + timedelta(days=ad_years * DAYS_IN_YEAR)
                
                if i == 0:
                    # In the first MD (balance MD), some ADs might be completely in the past
                    if ad_end <= birth_date:
                        ad_current_date = ad_end
                        continue
                    if ad_start < birth_date:
                        ad_start = birth_date
                        
                # Ensure AD end doesn't exceed MD end (due to float math precision)
                if ad_end > md_end or j == 8:
                    ad_end = md_end
                    
                results.append({
                    "level": "AD",
                    "lord": ad_lord,
                    "start_date": ad_start,
                    "end_date": ad_end
                })
                
                if levels >= 3:
                    # Generate PDs
                    pd_sequence = get_dasha_sequence_from(ad_lord)
                    pd_current_date = ad_start
                    
                    for k, pd_lord in enumerate(pd_sequence):
                        pd_years = (VIMSHOTTARI_YEARS[md_lord] * VIMSHOTTARI_YEARS[ad_lord] * VIMSHOTTARI_YEARS[pd_lord]) / (120.0 * 120.0)
                        
                        pd_start = pd_current_date
                        pd_end = pd_start + timedelta(days=pd_years * DAYS_IN_YEAR)
                        
                        if i == 0:
                            if pd_end <= birth_date:
                                pd_current_date = pd_end
                                continue
                            if pd_start < birth_date:
                                pd_start = birth_date
                                
                        if pd_end > ad_end or k == 8:
                            pd_end = ad_end
                            
                        results.append({
                            "level": "PD",
                            "lord": pd_lord,
                            "start_date": pd_start,
                            "end_date": pd_end
                        })
                        
                        pd_current_date = pd_end
                        
                ad_current_date = ad_end
                
        current_date = md_end
        
    return results
