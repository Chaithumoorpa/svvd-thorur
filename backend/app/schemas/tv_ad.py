from datetime import date
from typing import Annotated, Literal, Optional

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints, model_validator

from app.schemas.common import SafeUrl

Advertiser = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=100)]


def _required(value: str) -> str:
    if not value:
        raise ValueError("A banner image is required")
    return value


class TvAdInput(BaseModel):
    """Create and update both send the whole ad (the admin form always has every field)."""
    advertiser: Advertiser
    image_url: Annotated[SafeUrl, AfterValidator(_required)]
    placement: Literal["banner", "fullscreen"] = "banner"
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_active: bool = True
    sort_order: int = Field(default=0, ge=0, le=10000)

    @model_validator(mode="after")
    def _dates_in_order(self):
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValueError("End date cannot be before the start date")
        return self


class TvAdOut(BaseModel):
    id: int
    advertiser: str
    image_url: str
    placement: str
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_active: bool
    sort_order: int
    model_config = ConfigDict(from_attributes=True)
