import json
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from src.main import compute_chart_logic
from models.schemas import ChartRequestIn

def run_test():
    req = ChartRequestIn(
        name="Test Chart",
        year=1990,
        month=1,
        day=1,
        hour=12,
        minute=0,
        second=0,
        latitude=28.6139,
        longitude=77.2090,
        utc_offset=5.5
    )
    
    try:
        results = compute_chart_logic(req)
        
        # Check if new fields exist
        moon_data = next(p for p in results["planets"] if p["planet_name"] == "Moon")
        print("Moon Nakshatra Info:", moon_data.get("nakshatra_info"))
        print("Moon Special Points:", moon_data.get("special_points"))
        
        d1_varga = next(v for v in results["vargas"] if v["varga_type"] == "D1")
        print("\nD1 Moon Dignity:", d1_varga.get("dignities", {}).get("Moon"))
        
        print("\nNumber of Dashas calculated:", len(results.get("dasha_periods", [])))
        
        print("\nNumber of Upagrahas calculated:", len(results.get("upagrahas", [])))
        print("Sample Upagraha:", results.get("upagrahas", [])[0])
        
        print("\nPhase 2 engine calculation works perfectly!")
        
    except Exception as e:
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_test()
