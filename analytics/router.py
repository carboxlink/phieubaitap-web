from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, PlainTextResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates

from analytics.ads import (
    build_ads_txt,
    resolve_and_record_ad_click,
    resolve_and_record_campaign_click,
)
from core.config import BASE_DIR, settings

router = APIRouter()
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


@router.get("/donate", response_class=HTMLResponse)
def donate_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="donate.html",
        context={
            "brand_display": settings.BRAND_DISPLAY,
            "donate_url": settings.DONATE_URL.strip(),
            "donate_qr_image_url": settings.DONATE_QR_IMAGE_URL.strip(),
            "support_email": settings.LEGAL_SUPPORT_EMAIL,
        },
    )


@router.get("/pricing", include_in_schema=False)
@router.get("/vip", include_in_schema=False)
def retired_pricing_page():
    return RedirectResponse(url="/donate", status_code=302)


@router.get("/phap-ly", response_class=HTMLResponse)
@router.get("/dieu-khoan", response_class=HTMLResponse)
@router.get("/bao-mat", response_class=HTMLResponse)
@router.get("/chinh-sach-thanh-toan", response_class=HTMLResponse)
def legal_compliance_page(request: Request, tab: str = "dieu-khoan"):
    path = request.url.path.strip("/")
    active_tab = {
        "bao-mat": "bao-mat",
        "chinh-sach-thanh-toan": "thanh-toan",
        "dieu-khoan": "dieu-khoan",
    }.get(path, tab)
    return templates.TemplateResponse(
        request=request,
        name="legal_compliance.html",
        context={
            "brand_display": settings.BRAND_DISPLAY,
            "active_tab": active_tab,
            "legal": {
                "entity_name": settings.LEGAL_ENTITY_NAME,
                "tax_id": settings.LEGAL_TAX_ID,
                "issue_info": settings.LEGAL_ISSUE_INFO,
                "address": settings.LEGAL_ADDRESS,
                "representative": settings.LEGAL_REPRESENTATIVE,
                "phone": settings.LEGAL_SUPPORT_PHONE,
                "email": settings.LEGAL_SUPPORT_EMAIL,
            },
        },
    )


@router.get("/ads.txt", include_in_schema=False)
def ads_txt():
    content = build_ads_txt()
    if content is None:
        return Response(status_code=404)
    return PlainTextResponse(content)


@router.get("/go/campaign/{campaign_id}", include_in_schema=False)
def campaign_ad_click(campaign_id: int):
    target_url = resolve_and_record_campaign_click(campaign_id)
    if not target_url:
        return RedirectResponse(url="/", status_code=302)
    return RedirectResponse(url=target_url, status_code=302)


@router.get("/go/{ad_id}", include_in_schema=False)
def house_ad_click(ad_id: str):
    target_url = resolve_and_record_ad_click(ad_id)
    if not target_url:
        return RedirectResponse(url="/", status_code=302)
    return RedirectResponse(url=target_url, status_code=302)
