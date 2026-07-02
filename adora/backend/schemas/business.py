"""
Pydantic schemas for Business CRUD operations.
"""

from typing import Any, Dict, Optional

from pydantic import BaseModel


class BusinessCreate(BaseModel):
    """Schema for creating a new business entity."""
    organization_id: str
    name: str
    industry: str
    sub_industry: Optional[str] = None
    description: Optional[str] = None
    website_url: Optional[str] = None
    maturity: str = "startup"
    profile: Optional["BusinessProfileCreate"] = None


class BusinessProfileCreate(BaseModel):
    """Schema for creating a business profile."""
    business_phone: Optional[str] = None
    business_email: Optional[str] = None
    business_address: Optional[str] = None
    social_media_links: Optional[Dict[str, str]] = None
    onboarding_completed: bool = False


class BusinessUpdate(BaseModel):
    """Schema for updating a business."""
    name: Optional[str] = None
    description: Optional[str] = None
    website_url: Optional[str] = None
    maturity: Optional[str] = None
    is_active: Optional[bool] = None


class BusinessResponse(BaseModel):
    """Schema for business response."""
    id: str
    name: str
    industry: str
    sub_industry: Optional[str] = None
    description: Optional[str] = None
    website_url: Optional[str] = None
    maturity: str
    is_active: bool
    created_at: str
    updated_at: str


class BusinessProfileResponse(BaseModel):
    """Schema for business profile response."""
    id: str
    business_id: str
    business_phone: Optional[str] = None
    business_email: Optional[str] = None
    business_address: Optional[str] = None
    social_media_links: Optional[Dict[str, str]] = None
    onboarding_completed: bool
    onboarding_step: str
    created_at: str
    updated_at: str


class BusinessDnaResponse(BaseModel):
    """Schema for Business DNA response."""
    id: str
    business_id: str
    voice_profile: Optional[Dict[str, Any]] = None
    full_dna: Optional[Dict[str, Any]] = None
    extraction_confidence: Optional[str] = None
    created_at: str
    updated_at: str