"""Advertisement banners for the lobby TV (/tv)."""
from datetime import date
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.rbac import Permission
from app.models.tv_ad import TvAd
from app.models.user import User
from app.schemas.tv_ad import TvAdInput, TvAdOut
from app.schemas.upload import UploadUrlRequest, UploadUrlResponse
from app.services.storage_service import StorageService
from app.utils.dependencies import AuditContext, get_audit, get_db, get_storage_service, require_permission

router = APIRouter(prefix="/tv-ads", tags=["TV advertisements"])

_can_write = require_permission(Permission.CONTENT_WRITE)


def _ordered(db: Session):
    return db.query(TvAd).order_by(TvAd.sort_order, TvAd.id)


def _get(db: Session, ad_id: int) -> TvAd:
    ad = db.get(TvAd, ad_id)
    if not ad:
        raise HTTPException(status_code=404, detail="Advertisement not found")
    return ad


@router.get("", response_model=List[TvAdOut])
def running_ads(db: Session = Depends(get_db)):
    """Public: only banners that are switched on and inside their run dates today."""
    today = date.today()
    return _ordered(db).filter(
        TvAd.is_active.is_(True),
        or_(TvAd.start_date.is_(None), TvAd.start_date <= today),
        or_(TvAd.end_date.is_(None), TvAd.end_date >= today),
    ).limit(50).all()


@router.get("/admin/all", response_model=List[TvAdOut])
def all_ads(db: Session = Depends(get_db), _: User = Depends(_can_write)):
    return _ordered(db).limit(200).all()


@router.post("/upload-url", response_model=UploadUrlResponse)
def upload_url(payload: UploadUrlRequest, storage: StorageService = Depends(get_storage_service),
               _: User = Depends(_can_write)):
    # nested under gallery/ so it falls in the bucket's public-read prefix
    return storage.create_upload(payload.content_type, key_prefix="gallery/ads")


@router.post("", response_model=TvAdOut, status_code=201)
def create_ad(payload: TvAdInput, db: Session = Depends(get_db), audit: AuditContext = Depends(get_audit),
              _: User = Depends(_can_write)):
    ad = TvAd(**payload.model_dump())
    db.add(ad)
    db.commit()
    db.refresh(ad)
    audit.log("CREATE", "tv_ad", ad.id, f"Added TV advertisement for {ad.advertiser}")
    return ad


@router.put("/{ad_id}", response_model=TvAdOut)
def update_ad(ad_id: int, payload: TvAdInput, db: Session = Depends(get_db),
              audit: AuditContext = Depends(get_audit), _: User = Depends(_can_write)):
    ad = _get(db, ad_id)
    for key, value in payload.model_dump().items():
        setattr(ad, key, value)
    db.commit()
    db.refresh(ad)
    audit.log("UPDATE", "tv_ad", ad.id, f"Updated TV advertisement for {ad.advertiser}")
    return ad


@router.delete("/{ad_id}")
def delete_ad(ad_id: int, db: Session = Depends(get_db), audit: AuditContext = Depends(get_audit),
              _: User = Depends(_can_write)):
    ad = _get(db, ad_id)
    audit.log("DELETE", "tv_ad", ad.id, f"Deleted TV advertisement for {ad.advertiser}")
    db.delete(ad)
    db.commit()
    return {"message": "Advertisement deleted"}
