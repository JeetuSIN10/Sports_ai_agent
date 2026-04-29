from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Annotated, List
from pydantic import BaseModel, Field, field_validator, model_validator


class ReportStatus(str, Enum):
    COMPLETE   = "complete"
    PARTIAL    = "partial"    
    DRAFT      = "draft"      


BulletPoint = Annotated[
    str,
    Field(min_length=15, max_length=500)
]


class OriginHistorySection(BaseModel):
    """1. Origin & History"""

    heading: str = Field(default="1. 🏛️ Origin & Historical Evolution")
    invention_timeline: List[BulletPoint] = Field(
        min_length=2, max_length=5,
        description="Who invented it, where, and when (date/year). Key historical milestones."
    )
    historical_evolution: List[BulletPoint] = Field(
        min_length=2, max_length=5,
        description="How the sport evolved over time, major rule changes historically."
    )


class RulesGameplaySection(BaseModel):
    """2. Rules & Gameplay"""

    heading: str = Field(default="2. 📜 Rules & Gameplay")
    objective_and_scoring: List[BulletPoint] = Field(
        min_length=2, max_length=6,
        description="Main objective of the game and exactly how scoring works."
    )
    match_structure: List[BulletPoint] = Field(
        min_length=2, max_length=5,
        description="Duration, periods, halves, quarters, player count on field vs. squad."
    )
    infractions_foul_system: List[BulletPoint] = Field(
        min_length=2, max_length=5,
        description="Types of fouls, penalties, cards, or disciplinary actions."
    )


class EquipmentVenueSection(BaseModel):
    """3. Equipment & Venue"""

    heading: str = Field(default="3. 🏟️ Equipment, Field & Venue")
    field_dimensions: List[BulletPoint] = Field(
        min_length=2, max_length=5,
        description="Precise dimensions of the playing area, pitch, court, or track."
    )
    essential_equipment: List[BulletPoint] = Field(
        min_length=2, max_length=6,
        description="Ball sizing/weight, bat/racket/stick specs, nets, goal sizes."
    )
    protective_gear: List[BulletPoint] = Field(
        min_length=1, max_length=4,
        description="Mandatory or common protective items worn by players."
    )


class GoverningBodiesSection(BaseModel):
    """4. Governing Bodies"""

    heading: str = Field(default="4. 🏛️ Governing Bodies & Administration")
    international_federation: List[BulletPoint] = Field(
        min_length=2, max_length=5,
        description="Name of the main international governing body (e.g., FIFA, FIBA, ICC) and its founding year."
    )
    major_regional_bodies: List[BulletPoint] = Field(
        min_length=1, max_length=4,
        description="Notable regional or continental confederations."
    )


class TournamentsSection(BaseModel):
    """5. Major Tournaments & Competitions"""

    heading: str = Field(default="5. 🏆 Major Tournaments & Leagues")
    pinnacle_events: List[BulletPoint] = Field(
        min_length=2, max_length=5,
        description="World Cups, Olympic inclusion, major global championships."
    )
    top_domestic_leagues: List[BulletPoint] = Field(
        min_length=2, max_length=6,
        description="Most prominent professional domestic leagues or franchise tournaments globally."
    )


class AthletesSection(BaseModel):
    """6. Notable Athletes & Legends"""

    heading: str = Field(default="6. 🌟 Legendary & Current Athletes")
    all_time_legends: List[BulletPoint] = Field(
        min_length=2, max_length=8,
        description="The greatest of all time (GOATs) with their major defining achievements."
    )
    current_superstars: List[BulletPoint] = Field(
        min_length=2, max_length=8,
        description="The modern era's top active players."
    )


class ImpactSection(BaseModel):
    """7. Global Popularity, Culture & Economy"""

    heading: str = Field(default="7. 🌍 Global Popularity & Culture")
    fan_base_and_regions: List[BulletPoint] = Field(
        min_length=2, max_length=5,
        description="Estimated global fan base size and the main regions/countries where it is most popular."
    )
    economic_impact: List[BulletPoint] = Field(
        min_length=2, max_length=5,
        description="Commercial aspects, broadcasting rights, financial scale of the sport."
    )


class SportReport(BaseModel):
    """
    Complete structured profile for a specific sport.
    """

    # Metadata
    sport_name: str = Field(
        min_length=2,
        max_length=80,
        description="Name of the sport (Title Case)"
    )
    generated_at: str = Field(
        default_factory=lambda: datetime.now().isoformat(timespec="seconds"),
        description="ISO 8601 timestamp of report generation"
    )
    status: ReportStatus = Field(
        default=ReportStatus.DRAFT,
        description="Completeness status of the report"
    )
    data_sources_note: str = Field(
        default="Generated from web search results via AI comprehensive research agent.",
        description="Brief note on data provenance"
    )

    origin_history:   OriginHistorySection   = Field(description="Section 1: Origin & History")
    rules_gameplay:   RulesGameplaySection   = Field(description="Section 2: Rules & Gameplay")
    equipment_venue:  EquipmentVenueSection  = Field(description="Section 3: Equipment & Venue")
    governing_bodies: GoverningBodiesSection = Field(description="Section 4: Governing Bodies")
    tournaments:      TournamentsSection     = Field(description="Section 5: Tournaments & Leagues")
    athletes:         AthletesSection        = Field(description="Section 6: Athletes & Legends")
    impact:           ImpactSection          = Field(description="Section 7: Popularity & Impact")

    @field_validator("sport_name", mode="before")
    @classmethod
    def title_case_names(cls, v: str) -> str:
        """Normalize names to Title Case and strip whitespace."""
        return v.strip().title() if isinstance(v, str) else v

    @model_validator(mode="after")
    def check_completeness_status(self) -> SportReport:
        """
        Auto-set status to PARTIAL if any bullet list has a
        placeholder entry.
        """
        PLACEHOLDER_PHRASES = {
            "data not available",
            "under official review",
            "information currently being updated",
            "not found in sources",
        }
        report_json = self.model_dump_json().lower()
        for phrase in PLACEHOLDER_PHRASES:
            if phrase in report_json:
                self.status = ReportStatus.PARTIAL
                break
        else:
            self.status = ReportStatus.COMPLETE
        return self

    def section_count(self) -> int:
        return 7

    def _iter_sections(self):
        fields = [
            "origin_history", "rules_gameplay", "equipment_venue",
            "governing_bodies", "tournaments", "athletes", "impact"
        ]
        for f in fields:
            yield f, getattr(self, f)

    def summary(self) -> str:
        return (
            f"SportReport({self.sport_name}) "
            f"| status={self.status.value} | generated={self.generated_at}"
        )