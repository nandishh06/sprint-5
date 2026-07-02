"""
Stage 1: Input Validation

Validates onboarding data quality and produces warnings.
No marketing knowledge — purely structural validation.
"""

import re
from typing import List

from ...schemas.onboarding import OnboardingRequest, ValidationWarning


class InputValidator:
    """Validates onboarding input data quality."""

    URL_PATTERN = re.compile(
        r'^https?://'
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'
        r'localhost|'
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'
        r'(?::\d+)?'
        r'(?:/?|[/?]\S+)$', re.IGNORECASE
    )

    def validate(self, request: OnboardingRequest) -> List[ValidationWarning]:
        """Validate input data and return warnings."""
        warnings: List[ValidationWarning] = []

        self._check_business_name(request, warnings)
        self._check_products_services(request, warnings)
        self._check_description(request, warnings)
        self._check_target_audience(request, warnings)
        self._check_goal(request, warnings)
        self._check_budget(request, warnings)
        self._check_website(request, warnings)

        return warnings

    def _check_business_name(self, request: OnboardingRequest, warnings: List[ValidationWarning]):
        if not request.business_name or len(request.business_name.strip()) < 2:
            warnings.append(ValidationWarning(
                field="business_name",
                message="Business name is too short or missing",
                severity="error",
            ))

    def _check_products_services(self, request: OnboardingRequest, warnings: List[ValidationWarning]):
        if not request.products_services:
            warnings.append(ValidationWarning(
                field="products_services",
                message="No products or services provided. This limits business understanding.",
                severity="warning",
            ))

    def _check_description(self, request: OnboardingRequest, warnings: List[ValidationWarning]):
        if not request.business_description:
            warnings.append(ValidationWarning(
                field="business_description",
                message="No business description provided. Using industry defaults.",
                severity="info",
            ))

    def _check_target_audience(self, request: OnboardingRequest, warnings: List[ValidationWarning]):
        if not request.target_audience:
            warnings.append(ValidationWarning(
                field="target_audience",
                message="No target audience defined. Using industry defaults.",
                severity="info",
            ))

    def _check_goal(self, request: OnboardingRequest, warnings: List[ValidationWarning]):
        if not request.business_goal:
            warnings.append(ValidationWarning(
                field="business_goal",
                message="No business goal provided. Defaulting to brand awareness.",
                severity="info",
            ))

    def _check_budget(self, request: OnboardingRequest, warnings: List[ValidationWarning]):
        if not request.budget:
            warnings.append(ValidationWarning(
                field="budget",
                message="No budget provided. Defaulting to starter tier.",
                severity="info",
            ))

    def _check_website(self, request: OnboardingRequest, warnings: List[ValidationWarning]):
        if request.website and not self.URL_PATTERN.match(request.website):
            warnings.append(ValidationWarning(
                field="website",
                message="Website URL appears invalid. Expected format: https://example.com",
                severity="warning",
            ))