from typing import Optional
from pydantic import BaseModel, Field


class TeamMember(BaseModel):
    name: str
    role: str
    linkedin_url: Optional[str] = None


class CompanyIntel(BaseModel):
    company_overview: str = Field(
        description="A short 2-sentence summary of what the company does."
    )
    target_audience: str = Field(
        description="Who the product is built for (Ideal Customer Profile)."
    )
    contact_points: list[str] = Field(
        default_factory=list,
        description="Public or generic email addresses found on the site.",
    )
    key_leadership: list[TeamMember] = Field(
        default_factory=list,
        description="Names, roles, and LinkedIn URLs of leaders if found.",
    )
    data_confidence_score: float = Field(
        ge=0.0,
        le=1.0,
        description="Score between 0.0 and 1.0 showing how complete the data is.",
    )


class DomainResult(BaseModel):
    domain: str
    status: str
    pages_visited: list[str] = Field(default_factory=list)
    intelligence: Optional[CompanyIntel] = None
    error: Optional[str] = None