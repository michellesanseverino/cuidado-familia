from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from typing import List, Optional
import crud

app = FastAPI(
    title="Caregiver Assistance & Medical Management API",
    description="API to support daily medication tracking, stock management, and accessibility features for family caregiving.",
    version="1.0.0"
)

# Pydantic Schemas for Request/Response validation
class DoseConfirmRequest(BaseModel):
    confirmed_by: Optional[str] = "APP_MOTHER"

class LowStockMedicationResponse(BaseModel):
    id: int
    name: str
    dosage: str
    current_stock: int
    min_stock: int
    usage_instructions: Optional[str] = None

class PendingDoseResponse(BaseModel):
    dose_id: int
    medication_name: str
    dosage: str
    scheduled_time: str
    status: str
    instructions: Optional[str] = None

class MessageResponse(BaseModel):
    message: str


@app.get("/", tags=["Health"])
def read_root():
    """Health check endpoint."""
    return {"status": "online", "system": "Caregiver Assistance API"}


@app.get("/doses/pending/today", response_model=List[PendingDoseResponse], tags=["Dose Schedule"])
def get_today_pending_doses():
    """Retrieve all pending medication doses scheduled for today."""
    try:
        return crud.get_pending_doses_for_today()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving pending doses: {str(e)}"
        )


@app.post("/doses/{dose_id}/confirm", response_model=MessageResponse, tags=["Dose Schedule"])
def confirm_dose_taken(dose_id: int, payload: DoseConfirmRequest):
    """
    Mark a dose as TAKEN and automatically decrement 1 unit from medication stock.
    """
    success = crud.mark_dose_as_taken(dose_history_id=dose_id, confirmed_by=payload.confirmed_by)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Dose ID {dose_id} could not be confirmed. It may not exist or is already marked as TAKEN."
        )
    return {"message": f"Dose ID {dose_id} successfully marked as TAKEN and stock updated."}


@app.get("/medications/low-stock", response_model=List[LowStockMedicationResponse], tags=["Inventory"])
def get_low_stock_medications():
    """Retrieve list of medications that reached or dropped below their minimum stock threshold."""
    try:
        return crud.get_low_stock_medications()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving low stock medications: {str(e)}"
        )