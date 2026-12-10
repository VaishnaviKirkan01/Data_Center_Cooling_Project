from fastapi import APIRouter, HTTPException
from app.services.drift_service import run_drift_scan, get_drift_history

router = APIRouter()


@router.post("/scan")
def scan_drift():
    try:
        return run_drift_scan()
    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/history")
def drift_history():
    try:
        records = get_drift_history(limit=10)
        return {"total": len(records), "history": records}
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))
