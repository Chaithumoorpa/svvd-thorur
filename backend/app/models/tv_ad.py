from sqlalchemy import Boolean, Column, Date, Integer, String

from app.models.base import Base


class TvAd(Base):
    """A paid (or house) advertisement on the lobby TV (/tv): bottom banner or full screen."""
    __tablename__ = "tv_ads"

    id = Column(Integer, primary_key=True, index=True)
    advertiser = Column(String(100), nullable=False)
    image_url = Column(String(500), nullable=False)
    placement = Column(String(20), default="banner", nullable=False)  # banner | fullscreen
    # Inclusive run dates; NULL = no limit on that side, so a paid banner expires by itself.
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    sort_order = Column(Integer, default=0, nullable=False)
