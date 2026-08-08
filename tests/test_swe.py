import swisseph as swe
try:
    print("Testing swe.rise_trans...")
    jd = 2451545.0
    lat = 28.6
    lon = 77.2
    
    # Try 1: with geopos tuple and no starname
    try:
        r = swe.rise_trans(jd, swe.SUN, b"", swe.FLG_SWIEPH, swe.CALC_RISE, (lon, lat, 0.0), 0.0, 0.0)
        print("Success 1")
    except Exception as e:
        print("Failed 1:", e)
        
    # Try 2: with geopos tuple, no starname string but just skipping it
    try:
        r = swe.rise_trans(jd, swe.SUN, swe.FLG_SWIEPH, swe.CALC_RISE, (lon, lat, 0.0), 0.0, 0.0)
        print("Success 2")
    except Exception as e:
        print("Failed 2:", e)
        
    # Try 3: passing lon, lat, 0.0 instead of tuple (already failed, but let's see)
    try:
        r = swe.rise_trans(jd, swe.SUN, swe.FLG_SWIEPH, swe.CALC_RISE, lon, lat, 0.0)
        print("Success 3")
    except Exception as e:
        print("Failed 3:", e)
        
except Exception as e:
    print(e)
