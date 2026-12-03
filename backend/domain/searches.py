from core.errors import DomainError
from core.jobs import enqueue
from domain import revisions
from domain.pieces import block


def find(conn,key,*,lock=False):
    query="SELECT * FROM shape_searches WHERE id=%s"+(" FOR UPDATE" if lock else "")
    row=conn.execute(query,(key,)).fetchone()
    if row is None:
        raise DomainError(404,"Outline comparison not found")
    return row


def create(conn,code,actor):
    block(conn,code)
    row=conn.execute(
        "INSERT INTO shape_searches(anchor,submitter,accept_epoch) VALUES (%s,%s,%s) RETURNING id",
        (code,actor,revisions.current_epoch(conn)),
    ).fetchone()
    job=enqueue(conn,"rank-contours",{"search_id":row["id"]})
    conn.execute("UPDATE shape_searches SET job_id=%s WHERE id=%s",(job["id"],row["id"]))
    return {"search_id":row["id"],"job":job}
