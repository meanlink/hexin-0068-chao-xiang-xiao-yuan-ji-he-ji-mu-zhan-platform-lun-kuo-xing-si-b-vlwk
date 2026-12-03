from psycopg.types.json import Jsonb

from core.errors import DomainError
from domain import pieces,revisions,searches


def mark(conn,key,entry,actor):
    revisions.lock_epoch(conn)
    row=searches.find(conn,key,lock=True)
    if row["state"]!="ranked" or row["submitter"]==actor:
        raise DomainError(409,"An independent specialist must confirm a ranked outline")
    shape=conn.execute(
        "SELECT * FROM shape_neighbors WHERE search_id=%s AND candidate=%s",(key,entry.candidate),
    ).fetchone()
    if shape is None or not shape["within_thickness"] or shape["similarity"]<0.96:
        raise DomainError(409,"Shape and thickness criteria are both required for a paired display")
    if not shape["eligible"] or _stale(conn,row["anchor"],row["accept_epoch"]) or _stale(conn,entry.candidate,row["accept_epoch"]):
        raise DomainError(409,"Outline changed after this search; a fresh comparison and measurement are required")
    if entry.overlay_deviation > 1.2:
        raise DomainError(409,"Physical overlay edge gap must not exceed 1.2 mm")
    anchor=pieces.outline_snapshot(conn,row["anchor"])
    candidate=pieces.outline_snapshot(conn,entry.candidate)
    pair=conn.execute(
        "INSERT INTO overlay_pairs(search_id,candidate,overlay_deviation,stamp,specialist,"
        "anchor_revision,candidate_revision,anchor_outline,candidate_outline) "
        "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING *",
        (key,entry.candidate,entry.overlay_deviation,entry.stamp,actor,
         anchor["revision"],candidate["revision"],Jsonb(anchor),Jsonb(candidate)),
    ).fetchone()
    conn.execute("UPDATE shape_searches SET state='recorded' WHERE id=%s",(key,))
    return pair


def _stale(conn,code,epoch):
    snap=revisions.at(conn,code,epoch)
    return snap is None or snap["revision"]!=pieces.block(conn,code)["outline_revision"]
