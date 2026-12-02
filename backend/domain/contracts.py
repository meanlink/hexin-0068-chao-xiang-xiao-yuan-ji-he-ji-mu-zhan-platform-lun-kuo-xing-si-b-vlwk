from typing import Annotated
from pydantic import BaseModel,Field,StringConstraints

Code=Annotated[str,StringConstraints(pattern=r"^[A-Z0-9-]{3,24}$")]


class PairReview(BaseModel):
    candidate:Code
    stamp:Code
    overlay_deviation:Annotated[float,Field(ge=0,le=20,allow_inf_nan=False)]
