from datetime import datetime, timedelta

from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    func,
    Sequence,
    String,
    type_coerce,
)
from sqlalchemy.dialects import postgresql, sqlite
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import relationship

from src.models.enums.industry import Industry
from src.database.base_class import Base
from src.models.enums import EcommercePlatform


class Shop(Base):
    id = Column(
        BigInteger().with_variant(sqlite.INTEGER, "sqlite"),
        Sequence("hibernate_sequence"),
        primary_key=True,
        autoincrement=True,
    )
    name = Column(String)
    billing_date = Column(Date, default=lambda: datetime.now() + timedelta(days=14))
    currency = Column(String)
    iana_timezone = Column(String)
    location = Column(String)
    contact_email = Column(String)
    industries = Column(postgresql.ARRAY(String).with_variant(sqlite.JSON, "sqlite"))
    email_settings = Column(
        JSONB().with_variant(sqlite.JSON, "sqlite"),
        default={
            "weekly_report": True,
            "recent_outliers": True,
            "monthly_copywriter": True,
            "competitors_import_finished": True,
        },
    )
    onboarding_completed = Column(Boolean, default=False)
    intro_modal_shown = Column(Boolean, default=False)
    shopify_billing_plan = Column(String)
    partner_development = Column(Boolean)
    install_date = Column(DateTime, default=lambda: datetime.now())
    installed = Column(Boolean, default=True)
    contact_name = Column(String)
    shop_name = Column(String)
    mailchimp_subscriber_hash = Column(String)
    owner_id = Column(
        BigInteger().with_variant(sqlite.INTEGER, "sqlite"), ForeignKey("user.id"), nullable=True
    )
    platform = Column(Enum(EcommercePlatform, native_enum=False), nullable=False)
    closed = Column(Boolean, default=False)
    modules = Column(String, nullable=False)
    app = Column(String, nullable=False)
    owner_id = Column(
        BigInteger().with_variant(sqlite.INTEGER, "sqlite"), ForeignKey("user.id"), nullable=True
    )
    facebook_ad_accounts = relationship("FacebookAdAccount", back_populates="shop", lazy="dynamic")
    facebook_ads_insights = relationship("FacebookAdsInsights", back_populates="shop", lazy="dynamic")
    facebook_adset_insights = relationship("FacebookAdsetInsights", back_populates="shop", lazy="dynamic")
    facebook_ad_sets = relationship("FacebookAdset", back_populates="shop")
    facebook_daily_performance = relationship("FacebookDailyPerformance", back_populates="shop")
    orders = relationship("ShopifyOrder", back_populates="shop", lazy="dynamic")
    tiktok_ads_insights = relationship("TikTokAdsInsights", back_populates="shop", lazy="dynamic")
    google_ads_insights = relationship("GoogleAdsInsights", back_populates="shop", lazy="dynamic")
    google_ad_accounts = relationship("GoogleAdAccount", back_populates="shop", lazy="dynamic")
    tiktok_ad_accounts = relationship("TikTokAdAccount", back_populates="shop", lazy="dynamic")

    # the first of the shop's industries is its main one
    @hybrid_property
    def primary_industry(self) -> Industry:
        if not self.industries:
            return Industry.unknown
        return Industry(self.industries[0])

    @primary_industry.expression
    def primary_industry(cls):
        return func.coalesce(type_coerce(cls.industries, postgresql.ARRAY(String))[1], Industry.unknown.value)
