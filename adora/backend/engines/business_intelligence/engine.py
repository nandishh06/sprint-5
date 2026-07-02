"""
Business Intelligence Engine — Core Implementation

Transforms raw onboarding data into structured Business Intelligence.
Deterministic and rule-based. No LLM dependency.
"""

import re
from datetime import datetime, timezone
from typing import Dict, List, Optional

from ...schemas.onboarding import (
    BusinessDnaOutput,
    BusinessMaturityOutput,
    BusinessProfileOutput,
    CustomerPersona,
    OnboardingRequest,
    OnboardingResponse,
    ValidationWarning,
)


class BusinessIntelligenceEngine:
    """
    The first intelligence layer of Adora.

    Processes onboarding data through 8 stages to produce structured
    Business Intelligence that every downstream engine consumes.
    """

    # Industry-specific keyword maps for sub-industry detection
    INDUSTRY_KEYWORDS: Dict[str, Dict[str, List[str]]] = {
        "fashion": {
            "streetwear": ["streetwear", "urban", "hype", "sneaker"],
            "luxury": ["luxury", "premium", "designer", "high-end", "couture"],
            "sustainable": ["sustainable", "eco", "organic", "ethical", "green"],
            "athleisure": ["athleisure", "activewear", "sportswear", "yoga"],
            "vintage": ["vintage", "retro", "thrift", "second-hand"],
            "accessories": ["accessories", "bags", "jewelry", "watches", "belts"],
        },
        "skincare": {
            "organic": ["organic", "natural", "clean", "green", "botanical"],
            "clinical": ["clinical", "dermatologist", "medical", "professional"],
            "luxury": ["luxury", "premium", "high-end", "exclusive"],
            "k-beauty": ["k-beauty", "korean", "glass skin", "essence"],
            "men": ["men", "male", "beard", "shaving"],
        },
        "beauty": {
            "makeup": ["makeup", "cosmetics", "foundation", "lipstick"],
            "haircare": ["hair", "shampoo", "conditioner", "styling"],
            "nail": ["nail", "manicure", "pedicure", "gel"],
            "fragrance": ["fragrance", "perfume", "cologne", "scent"],
        },
        "salon": {
            "hair_salon": ["hair", "styling", "cut", "color", "blowout"],
            "nail_salon": ["nail", "manicure", "pedicure", "acrylic"],
            "barbershop": ["barber", "men", "beard", "shave", "fade"],
            "spa": ["spa", "massage", "facial", "wellness", "relaxation"],
        },
        "clinic": {
            "dental": ["dental", "dentist", "teeth", "smile", "orthodontic"],
            "aesthetic": ["aesthetic", "cosmetic", "botox", "filler", "laser"],
            "wellness": ["wellness", "health", "holistic", "nutrition"],
            "medical": ["medical", "clinic", "doctor", "healthcare", "primary"],
        },
        "gym": {
            "fitness": ["fitness", "gym", "workout", "training", "exercise"],
            "yoga": ["yoga", "pilates", "meditation", "mindfulness"],
            "crossfit": ["crossfit", "hiit", "functional", "bootcamp"],
            "personal_training": ["personal training", "coach", "one-on-one"],
            "boutique": ["boutique", "studio", "cycle", "barre", "pilates"],
        },
        "jewelry": {
            "fine_jewelry": ["fine", "diamond", "gold", "platinum", "precious"],
            "fashion_jewelry": ["fashion", "costume", "trendy", "affordable"],
            "handmade": ["handmade", "artisan", "craft", "unique", "bespoke"],
            "wedding": ["wedding", "engagement", "bridal", "ring", "band"],
        },
        "local_service": {
            "cleaning": ["cleaning", "maid", "janitorial", "housekeeping"],
            "plumbing": ["plumbing", "plumber", "pipe", "drain"],
            "electrical": ["electrical", "electrician", "wiring", "circuit"],
            "landscaping": ["landscaping", "lawn", "garden", "tree"],
            "hvac": ["hvac", "heating", "cooling", "ac", "furnace"],
            "moving": ["moving", "mover", "relocation", "storage"],
            "pet": ["pet", "dog", "cat", "grooming", "veterinary"],
            "photography": ["photography", "photographer", "photo", "videography"],
        },
    }

    # Communication style mapping by industry
    COMMUNICATION_STYLES: Dict[str, str] = {
        "fashion": "visual and aspirational",
        "jewelry": "emotional and prestige-driven",
        "skincare": "educational and benefit-focused",
        "beauty": "inspirational and trend-driven",
        "salon": "friendly and results-oriented",
        "clinic": "professional and trust-building",
        "gym": "motivational and community-driven",
        "local_service": "trustworthy and solution-oriented",
    }

    # Brand voice mapping by industry
    BRAND_VOICES: Dict[str, str] = {
        "fashion": "stylish and trend-aware",
        "jewelry": "elegant and aspirational",
        "skincare": "knowledgeable and caring",
        "beauty": "creative and confident",
        "salon": "warm and welcoming",
        "clinic": "professional and reassuring",
        "gym": "energetic and empowering",
        "local_service": "reliable and approachable",
    }

    # Audience type by industry
    AUDIENCE_TYPES: Dict[str, str] = {
        "fashion": "B2C",
        "jewelry": "B2C",
        "skincare": "B2C",
        "beauty": "B2C",
        "salon": "B2C",
        "clinic": "B2C",
        "gym": "B2C",
        "local_service": "B2C",
    }

    # Audience intent by industry
    AUDIENCE_INTENTS: Dict[str, str] = {
        "fashion": "browsing to purchase",
        "jewelry": "high intent (gift/milestone)",
        "skincare": "problem-solving to purchase",
        "beauty": "exploratory to purchase",
        "salon": "high intent (booking)",
        "clinic": "high intent (appointment)",
        "gym": "consideration to commitment",
        "local_service": "high intent (urgent need)",
    }

    # Budget tiers
    BUDGET_TIERS: Dict[str, str] = {
        "low": "starter",
        "medium": "growth",
        "high": "established",
    }

    # Platform recommendations by industry
    PLATFORM_BY_INDUSTRY: Dict[str, List[str]] = {
        "fashion": ["instagram", "pinterest", "tiktok"],
        "jewelry": ["instagram", "pinterest", "facebook"],
        "skincare": ["instagram", "tiktok", "youtube"],
        "beauty": ["instagram", "tiktok", "youtube"],
        "salon": ["instagram", "facebook", "google"],
        "clinic": ["google", "facebook", "instagram"],
        "gym": ["instagram", "facebook", "tiktok"],
        "local_service": ["google", "facebook", "nextdoor"],
    }

    def process(self, request: OnboardingRequest) -> OnboardingResponse:
        """
        Execute the full 8-stage Business Intelligence pipeline.

        Args:
            request: Validated onboarding input

        Returns:
            Complete Business Intelligence response
        """
        # Stage 1: Validate Input
        warnings = self._validate_input(request)

        # Stage 2: Normalize Data
        normalized = self._normalize_data(request)

        # Stage 3: Detect Industry
        industry_info = self._detect_industry(normalized)

        # Stage 4: Generate Business DNA
        dna = self._generate_business_dna(normalized, industry_info)

        # Stage 5: Assess Business Maturity
        maturity = self._assess_maturity(normalized)

        # Stage 6: Build Customer Persona
        persona = self._build_customer_persona(normalized, industry_info)

        # Stage 7: Generate Business Profile
        profile = self._generate_business_profile(normalized, industry_info)

        # Stage 8: Calculate Confidence
        confidence = self._calculate_confidence(normalized, warnings)

        return OnboardingResponse(
            business_id="",  # Set by service layer after persistence
            business_dna=dna,
            business_maturity=maturity,
            customer_persona=persona,
            business_profile=profile,
            validation_warnings=warnings,
            confidence_score=confidence,
            processed_at=datetime.now(timezone.utc).isoformat(),
        )

    def _validate_input(self, request: OnboardingRequest) -> List[ValidationWarning]:
        """Stage 1: Validate input data quality."""
        warnings: List[ValidationWarning] = []

        # Check required fields
        if not request.business_name or len(request.business_name.strip()) < 2:
            warnings.append(ValidationWarning(
                field="business_name",
                message="Business name is too short or missing",
                severity="error",
            ))

        if not request.products_services:
            warnings.append(ValidationWarning(
                field="products_services",
                message="No products or services provided. This limits business understanding.",
                severity="warning",
            ))

        if not request.business_description:
            warnings.append(ValidationWarning(
                field="business_description",
                message="No business description provided. Using industry defaults.",
                severity="info",
            ))

        if not request.target_audience:
            warnings.append(ValidationWarning(
                field="target_audience",
                message="No target audience defined. Using industry defaults.",
                severity="info",
            ))

        if not request.business_goal:
            warnings.append(ValidationWarning(
                field="business_goal",
                message="No business goal provided. Defaulting to brand awareness.",
                severity="info",
            ))

        if not request.budget:
            warnings.append(ValidationWarning(
                field="budget",
                message="No budget provided. Defaulting to starter tier.",
                severity="info",
            ))

        # Check website validity
        if request.website:
            url_pattern = re.compile(
                r'^https?://'  # http:// or https://
                r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain
                r'localhost|'  # localhost
                r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ip
                r'(?::\d+)?'  # optional port
                r'(?:/?|[/?]\S+)$', re.IGNORECASE
            )
            if not url_pattern.match(request.website):
                warnings.append(ValidationWarning(
                    field="website",
                    message="Website URL appears invalid. Expected format: https://example.com",
                    severity="warning",
                ))

        return warnings

    def _normalize_data(self, request: OnboardingRequest) -> dict:
        """Stage 2: Normalize and clean input data."""
        return {
            "business_name": request.business_name.strip(),
            "industry": request.industry.strip().lower(),
            "business_type": (request.business_type or "").strip(),
            "products_services": (request.products_services or "").strip(),
            "business_description": (request.business_description or "").strip(),
            "website": (request.website or "").strip(),
            "instagram": (request.instagram or "").strip(),
            "facebook": (request.facebook or "").strip(),
            "location": (request.location or "").strip(),
            "operating_region": (request.operating_region or "").strip(),
            "target_audience": (request.target_audience or "").strip(),
            "budget": (request.budget or "").strip().lower(),
            "business_goal": (request.business_goal or "").strip().lower(),
            "current_marketing_channels": (request.current_marketing_channels or "").strip().lower(),
            "pain_points": (request.pain_points or "").strip(),
            "preferred_tone": (request.preferred_tone or "").strip().lower(),
            "brand_style": (request.brand_style or "").strip(),
            "primary_cta": (request.primary_cta or "").strip(),
            "competitors": (request.competitors or "").strip(),
        }

    def _detect_industry(self, data: dict) -> dict:
        """Stage 3: Detect sub-industry and business category."""
        industry = data["industry"]
        combined_text = f"{data['products_services']} {data['business_description']} {data['business_type']}".lower()

        sub_industry = None
        category = industry.replace("_", " ").title()

        # Detect sub-industry from keywords
        if industry in self.INDUSTRY_KEYWORDS:
            best_match = None
            best_score = 0
            for sub, keywords in self.INDUSTRY_KEYWORDS[industry].items():
                score = sum(1 for kw in keywords if kw in combined_text)
                if score > best_score:
                    best_score = score
                    best_match = sub

            if best_match:
                sub_industry = best_match.replace("_", " ").title()
                category = f"{industry.replace('_', ' ').title()} - {sub_industry}"

        return {
            "industry": industry,
            "sub_industry": sub_industry,
            "category": category,
        }

    def _generate_business_dna(
        self, data: dict, industry_info: dict
    ) -> BusinessDnaOutput:
        """Stage 4: Generate structured Business DNA."""
        industry = industry_info["industry"]
        business_name = data["business_name"]
        products = data["products_services"] or "products/services"
        goal = data["business_goal"] or "brand awareness"

        # Business identity
        business_identity = f"{business_name} is a {industry.replace('_', ' ')} business offering {products}"

        # Brand positioning
        positioning_map = {
            "fashion": f"{business_name} positions itself as a style destination for {data.get('target_audience', 'fashion-conscious consumers')}",
            "jewelry": f"{business_name} positions itself as a purveyor of quality jewelry for {data.get('target_audience', 'discerning customers')}",
            "skincare": f"{business_name} positions itself as a skincare solution for {data.get('target_audience', 'skincare enthusiasts')}",
            "beauty": f"{business_name} positions itself as a beauty authority for {data.get('target_audience', 'beauty lovers')}",
            "salon": f"{business_name} positions itself as a trusted salon for {data.get('target_audience', 'local clients')}",
            "clinic": f"{business_name} positions itself as a professional healthcare provider for {data.get('target_audience', 'patients')}",
            "gym": f"{business_name} positions itself as a fitness partner for {data.get('target_audience', 'fitness seekers')}",
            "local_service": f"{business_name} positions itself as a reliable service provider for {data.get('target_audience', 'local customers')}",
        }
        brand_positioning = positioning_map.get(industry, f"{business_name} serves {data.get('target_audience', 'customers')}")

        # Target market
        target_market = data.get("target_audience") or f"Customers interested in {industry.replace('_', ' ')}"

        # Core offer
        core_offer = products

        # Strengths and weaknesses
        strengths = self._detect_strengths(data, industry)
        weaknesses = self._detect_weaknesses(data, industry)

        # Communication style
        communication_style = self.COMMUNICATION_STYLES.get(industry, "professional and clear")

        # Brand voice
        brand_voice = self.BRAND_VOICES.get(industry, "professional")

        # Growth goal
        growth_goal = self._map_growth_goal(goal)

        # Complexity estimate
        complexity = self._estimate_complexity(data, industry)

        # Confidence
        confidence = self._calculate_dna_confidence(data)

        return BusinessDnaOutput(
            business_identity=business_identity,
            brand_positioning=brand_positioning,
            target_market=target_market,
            core_offer=core_offer,
            audience_type=self.AUDIENCE_TYPES.get(industry, "B2C"),
            audience_intent=self.AUDIENCE_INTENTS.get(industry, "consideration"),
            business_category=industry_info["category"],
            marketing_maturity=self._detect_marketing_maturity(data),
            communication_style=communication_style,
            brand_voice=brand_voice,
            growth_goal=growth_goal,
            business_strengths=strengths,
            potential_weaknesses=weaknesses,
            estimated_complexity=complexity,
            confidence_score=confidence,
        )

    def _detect_strengths(self, data: dict, industry: str) -> List[str]:
        """Detect business strengths from input data."""
        strengths: List[str] = []

        # Industry-specific strengths
        industry_strengths = {
            "fashion": ["Visual brand potential", "Trend-driven appeal"],
            "jewelry": ["High perceived value", "Gift market potential"],
            "skincare": ["Recurring purchase potential", "Educational content opportunities"],
            "beauty": ["Visual content opportunities", "Social media friendly"],
            "salon": ["Local recurring customers", "Referral potential"],
            "clinic": ["High trust requirement met", "Professional authority"],
            "gym": ["Community building potential", "Recurring revenue model"],
            "local_service": ["Local market dominance potential", "High intent customers"],
        }
        strengths.extend(industry_strengths.get(industry, []))

        # Data-driven strengths
        if data["website"]:
            strengths.append("Has an online presence")
        if data["instagram"] or data["facebook"]:
            strengths.append("Active on social media")
        if data["products_services"]:
            strengths.append("Clear product/service offering")
        if data["target_audience"]:
            strengths.append("Defined target audience")
        if data["business_goal"]:
            strengths.append("Has clear business objectives")
        if data["competitors"]:
            strengths.append("Aware of competitive landscape")

        return strengths[:5]  # Max 5 strengths

    def _detect_weaknesses(self, data: dict, industry: str) -> List[str]:
        """Detect potential weaknesses from input data."""
        weaknesses: List[str] = []

        if not data["website"]:
            weaknesses.append("No website detected — limits credibility and tracking")
        if not data["instagram"] and not data["facebook"]:
            weaknesses.append("No social media presence detected")
        if not data["target_audience"]:
            weaknesses.append("Undefined target audience — may waste ad spend")
        if not data["business_goal"]:
            weaknesses.append("No clear business goal — campaigns may lack direction")
        if not data["pain_points"]:
            weaknesses.append("Customer pain points not identified — messaging may miss the mark")
        if not data["competitors"]:
            weaknesses.append("Competitive landscape unknown — positioning may be weak")
        if not data["products_services"]:
            weaknesses.append("Product/service offering unclear — creative direction limited")

        # Industry-specific weaknesses
        industry_weaknesses = {
            "local_service": ["Local competition may be intense", "Seasonal demand fluctuations possible"],
            "salon": ["High dependency on location", "Appointment cancellations impact revenue"],
            "clinic": ["Regulatory compliance requirements", "Longer sales cycle for consultations"],
            "gym": ["Seasonal membership fluctuations", "High churn rate common"],
        }
        weaknesses.extend(industry_weaknesses.get(industry, []))

        return weaknesses[:5]  # Max 5 weaknesses

    def _map_growth_goal(self, goal: str) -> str:
        """Map user's goal description to a structured growth goal."""
        goal_lower = goal.lower()

        if any(w in goal_lower for w in ["lead", "customer", "client", "appointment"]):
            return "Lead generation and customer acquisition"
        elif any(w in goal_lower for w in ["sale", "revenue", "sell", "product", "order"]):
            return "Sales and revenue growth"
        elif any(w in goal_lower for w in ["aware", "reach", "visibility", "brand"]):
            return "Brand awareness and reach"
        elif any(w in goal_lower for w in ["traffic", "visit", "website"]):
            return "Website traffic and engagement"
        elif any(w in goal_lower for w in ["loyalty", "retain", "repeat", "return"]):
            return "Customer loyalty and retention"
        elif any(w in goal_lower for w in ["engage", "follow", "social", "community"]):
            return "Social media engagement and community"
        else:
            return "Brand awareness and customer acquisition"

    def _estimate_complexity(self, data: dict, industry: str) -> str:
        """Estimate campaign complexity based on available data."""
        complexity_score = 0

        # More data = more complex (but better) campaigns
        if data["website"]:
            complexity_score += 1
        if data["instagram"] or data["facebook"]:
            complexity_score += 1
        if data["target_audience"]:
            complexity_score += 1
        if data["business_goal"]:
            complexity_score += 1
        if data["products_services"]:
            complexity_score += 1
        if data["competitors"]:
            complexity_score += 1
        if data["pain_points"]:
            complexity_score += 1
        if data["budget"]:
            complexity_score += 1

        if complexity_score <= 2:
            return "simple"
        elif complexity_score <= 5:
            return "moderate"
        else:
            return "complex"

    def _calculate_dna_confidence(self, data: dict) -> float:
        """Calculate confidence score for DNA generation."""
        score = 0.3  # Base confidence

        if data["products_services"]:
            score += 0.15
        if data["business_description"]:
            score += 0.1
        if data["target_audience"]:
            score += 0.1
        if data["business_goal"]:
            score += 0.1
        if data["website"]:
            score += 0.05
        if data["instagram"] or data["facebook"]:
            score += 0.05
        if data["pain_points"]:
            score += 0.05
        if data["competitors"]:
            score += 0.05
        if data["budget"]:
            score += 0.05

        return min(score, 1.0)

    def _detect_marketing_maturity(self, data: dict) -> str:
        """Detect marketing maturity level from input data."""
        score = 0

        if data["website"]:
            score += 1
        if data["instagram"]:
            score += 1
        if data["facebook"]:
            score += 1
        if data["current_marketing_channels"]:
            channels = data["current_marketing_channels"]
            if "google" in channels or "ads" in channels or "facebook" in channels:
                score += 1
            if "email" in channels:
                score += 1
            if "seo" in channels or "content" in channels:
                score += 1
        if data["budget"]:
            score += 1
        if data["competitors"]:
            score += 1

        if score <= 1:
            return "beginner"
        elif score <= 3:
            return "emerging"
        elif score <= 5:
            return "growing"
        else:
            return "established"

    def _assess_maturity(self, data: dict) -> BusinessMaturityOutput:
        """Stage 5: Assess business maturity level."""
        score = 0

        # Revenue indicators
        if data["budget"]:
            budget = data["budget"]
            if any(w in budget for w in ["500", "1000", "thousand", "k"]):
                score += 10
            if any(w in budget for w in ["5000", "10000", "10k", "5k"]):
                score += 20
            if any(w in budget for w in ["20000", "50000", "50k", "20k"]):
                score += 30

        # Online presence
        if data["website"]:
            score += 15
        if data["instagram"]:
            score += 10
        if data["facebook"]:
            score += 10

        # Marketing sophistication
        if data["current_marketing_channels"]:
            channels = data["current_marketing_channels"]
            channel_count = len([c for c in channels.split(",") if c.strip()])
            score += min(channel_count * 5, 20)

        # Business clarity
        if data["business_goal"]:
            score += 10
        if data["target_audience"]:
            score += 10
        if data["competitors"]:
            score += 5

        # Determine level
        if score < 20:
            level = "beginner"
            label = "Beginner"
        elif score < 40:
            level = "growing"
            label = "Growing"
        elif score < 65:
            level = "scaling"
            label = "Scaling"
        else:
            level = "established"
            label = "Established"

        # Generate indicators
        indicators = []
        if not data["website"]:
            indicators.append("No website — establish online presence")
        if not data["instagram"] and not data["facebook"]:
            indicators.append("No social media — build brand awareness channels")
        if not data["current_marketing_channels"]:
            indicators.append("No active marketing channels — start with one platform")
        if data["budget"] and any(w in data["budget"] for w in ["low", "small", "500", "1000"]):
            indicators.append("Limited budget — focus on high-ROI channels")
        if level == "beginner":
            indicators.append("Focus on foundational marketing setup")
        elif level == "growing":
            indicators.append("Expand to multiple channels")
        elif level == "scaling":
            indicators.append("Optimize and scale proven channels")
        elif level == "established":
            indicators.append("Diversify and innovate marketing strategy")

        return BusinessMaturityOutput(
            level=level,
            label=label,
            score=min(score, 100),
            indicators=indicators,
        )

    def _build_customer_persona(
        self, data: dict, industry_info: dict
    ) -> CustomerPersona:
        """Stage 6: Build initial customer persona from onboarding data."""
        industry = industry_info["industry"]

        # Age group by industry
        age_groups = {
            "fashion": "18-35",
            "jewelry": "25-55",
            "skincare": "20-45",
            "beauty": "18-40",
            "salon": "20-55",
            "clinic": "25-60",
            "gym": "18-45",
            "local_service": "25-65",
        }
        age_group = age_groups.get(industry, "18-55")

        # Location
        location = data.get("location") or data.get("operating_region") or "Local area"

        # Pain points
        pain_points: List[str] = []
        if data["pain_points"]:
            pain_points = [p.strip() for p in data["pain_points"].split(",") if p.strip()]

        # Add industry-specific pain points if none provided
        if not pain_points:
            industry_pains = {
                "fashion": ["Finding clothes that fit personal style", "Keeping up with trends on a budget"],
                "jewelry": ["Finding unique pieces", "Concerns about quality and authenticity"],
                "skincare": ["Confusion about which products work", "Dealing with specific skin concerns"],
                "beauty": ["Finding the right products", "Time-consuming beauty routines"],
                "salon": ["Finding a stylist who understands their needs", "Inconsistent results"],
                "clinic": ["Finding trusted healthcare providers", "Navigating treatment options"],
                "gym": ["Staying motivated", "Finding time to work out"],
                "local_service": ["Finding reliable service providers", "Getting fair pricing"],
            }
            pain_points = industry_pains.get(industry, ["Solving a specific need"])

        # Buying motivation
        motivations = {
            "fashion": "Self-expression and staying on-trend",
            "jewelry": "Celebrating milestones and self-gifting",
            "skincare": "Achieving healthy, glowing skin",
            "beauty": "Enhancing natural beauty and confidence",
            "salon": "Looking and feeling their best",
            "clinic": "Improving health and well-being",
            "gym": "Achieving fitness goals and feeling healthier",
            "local_service": "Solving an immediate problem or need",
        }
        buying_motivation = motivations.get(industry, "Meeting a specific need")

        # Preferred platforms
        preferred_platforms = self.PLATFORM_BY_INDUSTRY.get(industry, ["facebook", "instagram"])

        # Buying behaviour
        behaviours = {
            "fashion": "Impulse-driven, visual discovery, seasonal shopping",
            "jewelry": "Research-heavy, milestone-driven, considers reviews",
            "skincare": "Research-oriented, loyal to effective brands, routine-driven",
            "beauty": "Trend-following, influenced by reviews and tutorials",
            "salon": "Loyalty-driven, appointment-based, referral-influenced",
            "clinic": "Trust-driven, consultation-first, reviews-critical",
            "gym": "Commitment-phased, trial-oriented, community-influenced",
            "local_service": "Urgency-driven, price-sensitive, review-dependent",
        }
        buying_behaviour = behaviours.get(industry, "Considered purchase with research")

        return CustomerPersona(
            age_group=age_group,
            location=location,
            pain_points=pain_points,
            buying_motivation=buying_motivation,
            preferred_platforms=preferred_platforms,
            buying_behaviour=buying_behaviour,
        )

    def _generate_business_profile(
        self, data: dict, industry_info: dict
    ) -> BusinessProfileOutput:
        """Stage 7: Generate normalized Business Profile."""
        # Parse social media
        social_media: Dict[str, str] = {}
        if data["instagram"]:
            social_media["instagram"] = data["instagram"]
        if data["facebook"]:
            social_media["facebook"] = data["facebook"]

        # Parse marketing channels
        channels: List[str] = []
        if data["current_marketing_channels"]:
            channels = [c.strip() for c in data["current_marketing_channels"].split(",") if c.strip()]

        # Parse pain points
        pain_points: List[str] = []
        if data["pain_points"]:
            pain_points = [p.strip() for p in data["pain_points"].split(",") if p.strip()]

        # Parse competitors
        competitors: List[str] = []
        if data["competitors"]:
            competitors = [c.strip() for c in data["competitors"].split(",") if c.strip()]

        # Budget tier
        budget_tier = self._detect_budget_tier(data["budget"])

        return BusinessProfileOutput(
            business_name=data["business_name"],
            industry=industry_info["industry"],
            sub_industry=industry_info["sub_industry"],
            description=data["business_description"] or None,
            website=data["website"] or None,
            social_media=social_media,
            location=data["location"] or None,
            operating_region=data["operating_region"] or None,
            target_audience_summary=data["target_audience"] or None,
            budget_tier=budget_tier,
            primary_goal=data["business_goal"] or None,
            marketing_channels=channels,
            pain_points=pain_points,
            preferred_tone=data["preferred_tone"] or None,
            brand_style=data["brand_style"] or None,
            primary_cta=data["primary_cta"] or None,
            competitors=competitors,
        )

    def _detect_budget_tier(self, budget: str) -> Optional[str]:
        """Detect budget tier from budget description."""
        if not budget:
            return None

        if any(w in budget for w in ["low", "small", "minimal", "500", "1000"]):
            return "starter"
        elif any(w in budget for w in ["medium", "moderate", "5000", "10000", "10k"]):
            return "growth"
        elif any(w in budget for w in ["high", "large", "significant", "20000", "50000", "50k"]):
            return "established"
        else:
            return "starter"

    def _calculate_confidence(
        self, data: dict, warnings: List[ValidationWarning]
    ) -> float:
        """Stage 8: Calculate overall confidence score."""
        # Start with DNA confidence
        confidence = self._calculate_dna_confidence(data)

        # Reduce for errors
        error_count = sum(1 for w in warnings if w.severity == "error")
        confidence -= error_count * 0.1

        # Reduce for warnings
        warning_count = sum(1 for w in warnings if w.severity == "warning")
        confidence -= warning_count * 0.05

        return max(confidence, 0.1)