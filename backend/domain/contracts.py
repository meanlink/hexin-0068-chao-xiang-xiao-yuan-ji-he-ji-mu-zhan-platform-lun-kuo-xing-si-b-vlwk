from typing import Annotated
from pydantic import BaseModel,Field,StringConstraints

Code=Annotated[str,StringConstraints(pattern=r"^[A-Z0-9-]{3,24}$")]


class PairReview(BaseModel):
    candidate:Code
    stamp:Code
    overlay_deviation:Annotated[float,Field(ge=0,le=20,allow_inf_nan=False)]


class RetraceEdge(BaseModel):
    vertex_a:Annotated[int,Field(ge=0,le=9)]
    vertex_b:Annotated[int,Field(ge=0,le=9)]
    stride:Annotated[float,Field(ge=1,le=1000,allow_inf_nan=False)]


class RetraceRequest(BaseModel):
    edges:Annotated[list[RetraceEdge],Field(min_length=4,max_length=45)]
    thickness_mm:Annotated[float,Field(ge=1,le=60,allow_inf_nan=False)]|None=None
    survey_vertices:Annotated[list[Annotated[int,Field(ge=0,le=9)]],Field(max_length=16)]=[]
