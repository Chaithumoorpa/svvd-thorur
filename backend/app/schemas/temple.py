from datetime import datetime, time
from typing import Annotated, List, Literal, Optional, get_args

from pydantic import (
    AfterValidator, BaseModel, ConfigDict, EmailStr, Field, StringConstraints, field_validator,
    model_validator,
)

from app.schemas.common import OptionalSafeUrl, blank_to_none

# Sections the lobby TV (/tv) can show. Only public content - tickets, messages, donors,
# donations, finance, users and the audit log are private and can never appear on a screen.
TvSection = Literal["welcome", "timings", "poojas", "blessings", "festivals", "announcements",
                    "gallery", "committee", "qr", "ads", "fullads", "ticker"]
TV_SECTIONS: List[str] = list(get_args(TvSection))

Name150 = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=150)]
# Registration / 80G numbers as printed on the certificates: letters, digits and
# the usual separators (e.g. "AAATS1234F/05/24-25/T-0123/80G", "123/2015").
OfficialNumber = Annotated[str, StringConstraints(
    strip_whitespace=True, min_length=2, max_length=100, pattern=r"^[A-Za-z0-9][A-Za-z0-9 /.\-()]*$",
)]


class TempleUpdate(BaseModel):
    """Editable temple profile. Every field optional (PUT behaves like a partial update)."""
    name: Optional[Name150] = None
    deity_name: Optional[str] = Field(default=None, max_length=100)
    tagline: Optional[str] = Field(default=None, max_length=200)
    history: Optional[str] = Field(default=None, max_length=20000)
    address: Optional[str] = Field(default=None, max_length=300)
    village: Optional[str] = Field(default=None, max_length=100)
    district: Optional[str] = Field(default=None, max_length=100)
    state: Optional[str] = Field(default=None, max_length=100)
    pincode: Optional[str] = Field(default=None, max_length=10, pattern=r"^[0-9]{5,10}$|^$")
    map_url: OptionalSafeUrl = None
    contact_phone: Optional[str] = Field(default=None, max_length=20)
    contact_email: Optional[EmailStr] = None
    whatsapp_number: Optional[str] = Field(default=None, max_length=20)
    hero_image_url: OptionalSafeUrl = None
    facebook_url: OptionalSafeUrl = None
    instagram_url: OptionalSafeUrl = None
    youtube_url: OptionalSafeUrl = None
    tv_sections: Optional[List[TvSection]] = None
    upi_vpa: Optional[str] = Field(default=None, max_length=100, pattern=r"^[\w.\-]{2,100}@[a-zA-Z0-9.]{2,64}$")
    bank_account_name: Optional[Name150] = None
    registration_number: Optional[OfficialNumber] = None
    pan_number: Optional[str] = Field(default=None, pattern=r"^[A-Z]{5}[0-9]{4}[A-Z]$")
    eighty_g_number: Optional[OfficialNumber] = None

    @model_validator(mode="before")
    @classmethod
    def _blank_strings(cls, data):
        if isinstance(data, dict):
            data = {k: blank_to_none(v) for k, v in data.items()}
            if isinstance(data.get("pan_number"), str):
                data["pan_number"] = data["pan_number"].strip().upper()
        return data


class TempleOut(BaseModel):
    """Everything here is intentionally public."""
    id: int
    name: str
    deity_name: Optional[str] = None
    tagline: Optional[str] = None
    history: Optional[str] = None
    address: Optional[str] = None
    village: Optional[str] = None
    district: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    map_url: Optional[str] = None
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None
    whatsapp_number: Optional[str] = None
    hero_image_url: Optional[str] = None
    facebook_url: Optional[str] = None
    instagram_url: Optional[str] = None
    youtube_url: Optional[str] = None
    tv_sections: List[str] = Field(default_factory=lambda: list(TV_SECTIONS))
    upi_vpa: Optional[str] = None
    bank_account_name: Optional[str] = None
    registration_number: Optional[str] = None
    pan_number: Optional[str] = None
    eighty_g_number: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

    @field_validator("tv_sections", mode="before")
    @classmethod
    def _split_tv_sections(cls, v):
        # stored as comma-separated text; NULL means "show everything"
        if v is None:
            return list(TV_SECTIONS)
        return [x for x in v.split(",") if x in TV_SECTIONS] if isinstance(v, str) else v


class HundiQrOut(BaseModel):
    """e-Hundi: a UPI deep-link QR the temple generates from its own VPA - a
    direct devotee-to-temple transfer, never processed by this backend."""
    configured: bool
    upi_vpa: Optional[str] = None
    # The bank account holder name the devotee's UPI app will show (falls back
    # to the temple's name when Admin -> Temple Info doesn't set one).
    payee_name: Optional[str] = None
    qr_base64: Optional[str] = None
    # The same payment link the QR encodes - a phone can open it directly
    # ("Donate via UPI") instead of scanning its own screen.
    upi_uri: Optional[str] = None
    # Shown with the QR (and on its printed poster) so a devotee can check
    # they are paying the registered temple.
    registration_number: Optional[str] = None
    pan_number: Optional[str] = None
    eighty_g_number: Optional[str] = None


class TimingBase(BaseModel):
    label: Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=100)]
    start_time: time
    end_time: time
    days: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)] = "Daily"
    note: Optional[str] = Field(default=None, max_length=300)
    sort_order: int = Field(default=0, ge=0, le=1000)
    is_active: bool = True

    @model_validator(mode="after")
    def _order(self):
        if self.end_time <= self.start_time:
            raise ValueError("End time must be after start time")
        return self


class TimingCreate(TimingBase):
    pass


class TimingUpdate(BaseModel):
    label: Optional[Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=100)]] = None
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    days: Optional[Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]] = None
    note: Optional[str] = Field(default=None, max_length=300)
    sort_order: Optional[int] = Field(default=None, ge=0, le=1000)
    is_active: Optional[bool] = None


class TimingOut(BaseModel):
    """Output model: no input validators, so stored rows always serialise."""
    id: int
    label: str
    start_time: time
    end_time: time
    days: str
    note: Optional[str] = None
    sort_order: int
    is_active: bool
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)


class CommitteeMemberPublic(BaseModel):
    """Public committee entry - deliberately has NO phone/email."""
    id: int
    name: str
    position: Optional[str] = None
    photo_url: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)
