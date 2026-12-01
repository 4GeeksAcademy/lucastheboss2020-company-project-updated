from fastapi import APIRouter, Depends, FastAPI, HTTPException, status
from backend.auth import get_current_user
from .models import (
    RateUpdate,
    StatusUpdate,
    SupplierCategoriesResponse,
    SupplierInput,
    SupplierListRead,
    SupplierRead,
    SupplierStatus,
    VALID_CATEGORIES,
)
from .data import get_all, get_one, create, update_rate, update_status, delete_one
from backend.error_handlers import install_api_error_handlers

router = APIRouter(dependencies=[Depends(get_current_user)])


@router.get("/suppliers", response_model=list[SupplierListRead])
def list_suppliers(country: str = None, category: str = None):
    results = get_all()
    if country:
        results = [r for r in results if r.get("country", "").lower() == country.lower()]
    if category:
        results = [r for r in results if category.lower() in [c.lower() for c in r.get("categories", [])]]
    return results


@router.get("/suppliers/{supplier_id}", response_model=SupplierRead)
def get_supplier(supplier_id: int):
    record = get_one(supplier_id)
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")
    return record


@router.post("/suppliers", response_model=SupplierRead, status_code=status.HTTP_201_CREATED)
def create_supplier(payload: SupplierInput):
    data = payload.model_dump()
    if isinstance(data["status"], SupplierStatus):
        data["status"] = data["status"].value
    return create(data)


@router.patch("/suppliers/{supplier_id}/rate", response_model=SupplierRead)
def change_rate(supplier_id: int, payload: RateUpdate):
    record = update_rate(supplier_id, payload.rate_per_shipment)
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")
    return record


@router.patch("/suppliers/{supplier_id}/status", response_model=SupplierRead)
def change_status(supplier_id: int, payload: StatusUpdate):
    record = update_status(supplier_id, payload.status.value)
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")
    return record


@router.delete("/suppliers/{supplier_id}", status_code=status.HTTP_204_NO_CONTENT, response_model=None)
def delete_supplier(supplier_id: int):
    if not delete_one(supplier_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")


@router.get("/suppliers/categories/list", response_model=SupplierCategoriesResponse)
def list_categories():
    """Return the list of valid TrackFlow supplier categories."""
    return {"categories": VALID_CATEGORIES}


app = FastAPI(title="Suppliers API")
install_api_error_handlers(app)
app.include_router(router)
