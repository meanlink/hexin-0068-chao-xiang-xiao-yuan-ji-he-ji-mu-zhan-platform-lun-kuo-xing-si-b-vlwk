from fastapi import APIRouter,Depends

from core.access import allow
from core.db import transaction
from domain import overlay,records,retrace,searches
from domain.contracts import Code,PairReview,RetraceRequest

router=APIRouter()


@router.get("/blocks/{code}/outline")
def contour(code:Code,_=Depends(allow())):
    with transaction() as conn:
        return records.contour(conn,code)


@router.post("/blocks/{code}/retrace")
def retrace_outline(code:Code,body:RetraceRequest,user=Depends(allow("operator","admin"))):
    with transaction() as conn:
        return retrace.submit(conn,code,body,user["id"])


@router.post("/blocks/{code}/compare",status_code=202)
def compare(code:Code,user=Depends(allow("operator","admin"))):
    with transaction() as conn:
        return searches.create(conn,code,user["id"])


@router.get("/shape-searches/{key}")
def result(key:int,_=Depends(allow())):
    with transaction() as conn:
        return records.result(conn,key)


@router.post("/shape-searches/{key}/overlay-proof",status_code=201)
def accept(key:int,body:PairReview,user=Depends(allow("admin"))):
    with transaction() as conn:
        return overlay.mark(conn,key,body,user["id"])
