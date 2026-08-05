import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from clients.database import engine, init_db, get_db
from models import schemas, db_models
from engine.ephemeris import get_julian_day
from engine.planets import calculate_planets, calculate_houses
from engine.vargas import generate_all_vargas
from engine.ashtakavarga import calculate_ashtakavarga
from engine.upagrahas import calculate_all_upagrahas
from engine.dasha import calculate_vimshottari_dasha
from datetime import datetime

app = FastAPI(title="Agentic Astrologer", version="1.0.0")

@app.on_event("startup")
def startup_event():
    init_db()

def compute_chart_logic(request: schemas.ChartRequestIn) -> Dict[str, Any]:
    # 1. Calculate Julian Day
    jd = get_julian_day(
        year=request.year,
        month=request.month,
        day=request.day,
        hour=request.hour,
        minute=request.minute,
        second=request.second,
        utc_offset=request.utc_offset
    )
    
    # 2. Planetary positions & Houses
    planets = calculate_planets(jd)
    ascendant_lon, house_cusps = calculate_houses(jd, request.latitude, request.longitude)
    
    # 3. Add ascendant to the list of bodies for Varga calculations
    all_bodies = list(planets)
    all_bodies.append({
        "planet_name": "Ascendant",
        "longitude": ascendant_lon,
        "latitude": 0.0,
        "is_retrograde": False
    })
    
    # 4. Divisional Charts (Vargas)
    vargas = generate_all_vargas(all_bodies)
    
    # 5. Ashtakavarga
    ashtakavarga = calculate_ashtakavarga(planets, ascendant_lon)
    
    # 6. Upagrahas and Dasha
    sun_lon = next(p["longitude"] for p in planets if p["planet_name"] == "Sun")
    moon_lon = next(p["longitude"] for p in planets if p["planet_name"] == "Moon")
    
    upagrahas = calculate_all_upagrahas(jd, request.latitude, request.longitude, sun_lon)
    
    birth_date = datetime(request.year, request.month, request.day, request.hour, request.minute, request.second)
    dashas = calculate_vimshottari_dasha(moon_lon, birth_date, levels=3)
    
    return {
        "planets": planets,
        "vargas": vargas,
        "ashtakavarga": ashtakavarga,
        "upagrahas": upagrahas,
        "dasha_periods": dashas
    }

@app.post("/api/v1/chart/calculate", response_model=schemas.ChartResponse)
def calculate_chart(request: schemas.ChartRequestIn):
    """Calculate a single chart synchronously."""
    try:
        results = compute_chart_logic(request)
        
        return schemas.ChartResponse(
            id=None,
            request=request,
            planets=results["planets"],
            vargas=results["vargas"],
            ashtakavarga=results["ashtakavarga"],
            dasha_periods=results["dasha_periods"],
            upagrahas=results["upagrahas"],
            status="PROCESSED"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/chart/batch-ingest")
def batch_ingest(requests: List[schemas.ChartRequestIn], db: Session = Depends(get_db)):
    """Ingest multiple chart requests into the database for batch processing."""
    db_requests = []
    for req in requests:
        db_req = db_models.ChartRequest(
            name=req.name,
            year=req.year,
            month=req.month,
            day=req.day,
            hour=req.hour,
            minute=req.minute,
            second=req.second,
            latitude=req.latitude,
            longitude=req.longitude,
            utc_offset=req.utc_offset,
            status=db_models.ChartStatus.PENDING
        )
        db.add(db_req)
        db_requests.append(db_req)
    
    db.commit()
    
    # SQLAlchemy populates the .id field after commit
    chart_ids = [req.id for req in db_requests]
    
    return {
        "message": f"Ingested {len(db_requests)} charts. Run /process-batch to calculate.",
        "chart_ids": chart_ids
    }

def process_pending_charts(db: Session):
    pending = db.query(db_models.ChartRequest).filter(db_models.ChartRequest.status == db_models.ChartStatus.PENDING).all()
    for req in pending:
        try:
            # Reconstruct Pydantic schema for computation
            schema_req = schemas.ChartRequestIn(
                name=req.name,
                year=req.year,
                month=req.month,
                day=req.day,
                hour=req.hour,
                minute=req.minute,
                second=req.second,
                latitude=req.latitude,
                longitude=req.longitude,
                utc_offset=req.utc_offset
            )
            
            results = compute_chart_logic(schema_req)
            
            # Save Planets
            for p in results["planets"]:
                db_planet = db_models.PlanetaryPosition(
                    chart_id=req.id,
                    planet_name=p["planet_name"],
                    longitude=p["longitude"],
                    latitude=p["latitude"],
                    is_retrograde=p["is_retrograde"],
                    nakshatra_info=p.get("nakshatra_info"),
                    special_points=p.get("special_points")
                )
                db.add(db_planet)
                
            # Save Vargas
            for v in results["vargas"]:
                db_varga = db_models.DivisionalChart(
                    chart_id=req.id,
                    varga_type=v["varga_type"],
                    positions=v["positions"],
                    dignities=v.get("dignities")
                )
                db.add(db_varga)
                
            # Save Dashas
            for d in results["dasha_periods"]:
                db_dasha = db_models.DashaPeriod(
                    chart_id=req.id,
                    level=d["level"],
                    lord=d["lord"],
                    start_date=d["start_date"],
                    end_date=d["end_date"]
                )
                db.add(db_dasha)
                
            # Save Upagrahas
            for u in results["upagrahas"]:
                db_upagraha = db_models.Upagraha(
                    chart_id=req.id,
                    name=u["name"],
                    longitude=u["longitude"],
                    sign=u["sign"]
                )
                db.add(db_upagraha)
                
            req.status = db_models.ChartStatus.PROCESSED
        except Exception as e:
            req.status = db_models.ChartStatus.FAILED
            print(f"Error processing chart {req.id}: {e}")
            
    db.commit()

@app.post("/api/v1/chart/process-batch")
def process_batch(background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """Triggers background processing of all PENDING charts in the database."""
    # Start processing in a background task
    background_tasks.add_task(process_pending_charts, db)
    return {"message": "Batch processing started in the background."}

@app.get("/api/v1/chart/{chart_id}")
def get_chart(chart_id: int, db: Session = Depends(get_db)):
    """Retrieve a chart and its computed data from the database."""
    req = db.query(db_models.ChartRequest).filter(db_models.ChartRequest.id == chart_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Chart not found in database")
        
    return {
        "id": req.id,
        "name": req.name,
        "status": req.status.value,
        "planets": [{"planet_name": p.planet_name, "longitude": p.longitude, "latitude": p.latitude, "is_retrograde": p.is_retrograde, "nakshatra_info": p.nakshatra_info, "special_points": p.special_points} for p in req.planets],
        "vargas": [{"varga_type": v.varga_type, "positions": v.positions, "dignities": v.dignities} for v in req.vargas],
        "dasha_periods": [{"level": d.level, "lord": d.lord, "start_date": d.start_date, "end_date": d.end_date} for d in req.dashas],
        "upagrahas": [{"name": u.name, "longitude": u.longitude, "sign": u.sign} for u in req.upagrahas]
    }
