from fastapi import APIRouter
from fastapi.responses import JSONResponse, RedirectResponse

router = APIRouter(tags=["Retired billing"])


@router.get("/pricing", include_in_schema=False)
@router.get("/vip", include_in_schema=False)
def retired_pricing_page():
    return RedirectResponse(url="/donate", status_code=302)


@router.post("/billing/create-order", include_in_schema=False)
@router.post("/api/sepay/webhook", include_in_schema=False)
@router.post("/billing/simulate-webhook/{tx_code}", include_in_schema=False)
def retired_payment_endpoint(tx_code: str = ""):
    return JSONResponse(
        status_code=410,
        content={"success": False, "error": "Purchases and payment processing are disabled."},
    )
