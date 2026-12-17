from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import json
from app.db.database import get_db
from app.models.user import User
from app.models.package import Package
from app.api.schemas import PackageCreate, PackageResponse, PackageUpdate, TrackingInfo, CarrierInfo, CarrierDetectRequest, DetectedCarriers
from app.api.deps import get_current_active_user
from app.strategies import keydelivery
from app.data.carriers import CARRIERS

router = APIRouter()

CARRIER_NAMES = dict(CARRIERS)


def _detect_supported(tracking_number: str) -> List[dict]:
    """Carriers KeyDelivery suggests for a number, limited to the ones we support."""
    return [
        {"carrier_id": item["carrier_id"], "carrier_name": CARRIER_NAMES[item["carrier_id"]]}
        for item in keydelivery.detect_carrier(tracking_number)
        if item.get("carrier_id") in CARRIER_NAMES
    ]


def _resolve_carrier(carrier: str, tracking_number: str) -> str:
    """Validate a carrier id. "auto" becomes the first detected carrier, if any."""
    carrier = carrier.lower()
    if carrier == "auto":
        detected = _detect_supported(tracking_number)
        return detected[0]["carrier_id"] if detected else "auto"
    if carrier not in CARRIER_NAMES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported carrier: {carrier}"
        )
    return carrier


@router.get("/carriers", response_model=CarrierInfo)
def get_supported_carriers():
    """Get list of supported carriers with IDs and names."""
    carrier_ids = [carrier_id for carrier_id, _ in CARRIERS]
    return {"carriers": carrier_ids}


@router.post("/detect", response_model=DetectedCarriers)
def detect_carriers(
    request: CarrierDetectRequest,
    current_user: User = Depends(get_current_active_user)
):
    """Suggest carriers for a tracking number."""
    return {"carriers": _detect_supported(request.tracking_number)}


@router.post("/", response_model=PackageResponse, status_code=status.HTTP_201_CREATED)
def create_package(
    package: PackageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Add a new package to track."""
    # Validate tracking number format
    if not keydelivery.validate_tracking_number(package.tracking_number):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid tracking number format for {package.carrier}"
        )
    
    carrier = _resolve_carrier(package.carrier, package.tracking_number)
    
    # Create package
    db_package = Package(
        tracking_number=package.tracking_number,
        carrier=carrier,
        user_id=current_user.id,
        description=package.description
    )
    
    db.add(db_package)
    db.commit()
    db.refresh(db_package)
    
    return db_package


@router.get("/", response_model=List[PackageResponse])
def list_packages(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    skip: int = 0,
    limit: int = 100
):
    """List all packages for the current user."""
    packages = db.query(Package).filter(
        Package.user_id == current_user.id
    ).offset(skip).limit(limit).all()
    
    return packages


@router.get("/{package_id}", response_model=PackageResponse)
def get_package(
    package_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific package."""
    package = db.query(Package).filter(
        Package.id == package_id,
        Package.user_id == current_user.id
    ).first()
    
    if not package:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Package not found"
        )
    
    return package


@router.put("/{package_id}", response_model=PackageResponse)
def update_package(
    package_id: int,
    package_update: PackageUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update a package."""
    package = db.query(Package).filter(
        Package.id == package_id,
        Package.user_id == current_user.id
    ).first()
    
    if not package:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Package not found"
        )
    
    if package_update.carrier is not None:
        carrier = _resolve_carrier(package_update.carrier, package.tracking_number)
        if carrier != package.carrier:
            # Cached tracking data belongs to the previous carrier
            package.carrier = carrier
            package.status = None
            package.last_location = None
            package.tracking_data = None
    
    if package_update.description is not None:
        package.description = package_update.description
    
    db.commit()
    db.refresh(package)
    
    return package


@router.delete("/{package_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_package(
    package_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete a package."""
    package = db.query(Package).filter(
        Package.id == package_id,
        Package.user_id == current_user.id
    ).first()
    
    if not package:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Package not found"
        )
    
    db.delete(package)
    db.commit()
    
    return None


@router.get("/{package_id}/track", response_model=TrackingInfo)
def track_package(
    package_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get real-time tracking information for a package."""
    package = db.query(Package).filter(
        Package.id == package_id,
        Package.user_id == current_user.id
    ).first()
    
    if not package:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Package not found"
        )
    
    # Detection may have failed when the package was added, so try again
    if package.carrier == "auto":
        package.carrier = _resolve_carrier("auto", package.tracking_number)
        db.commit()
    
    # Track the package using KeyDelivery
    tracking_info = keydelivery.track(package.tracking_number, package.carrier)
    
    # Update package with latest info
    if tracking_info.get("error") is None:
        package.status = tracking_info.get("status")
        package.last_location = tracking_info.get("location")
        package.tracking_data = json.dumps(tracking_info)
        db.commit()
    
    return tracking_info
