from typing import Literal
from pydantic import BaseModel, Field

class RunRequest(BaseModel):
    station: Literal["iss", "tiangong"] = "tiangong"
    scenario: str = "power_shortfall"
    policy: Literal["rule_based", "single_agent", "coordinated_safety_gated"] = "coordinated_safety_gated"
    seed: int = Field(default=17, ge=0, le=1_000_000)
    human_approved: bool = False
