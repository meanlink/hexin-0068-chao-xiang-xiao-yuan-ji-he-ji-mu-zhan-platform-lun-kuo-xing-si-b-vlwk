from core.errors import DomainError
from domain import searches


def mark(conn,key,entry,actor):
    row=searches.find(conn,key,lock=True)
    if row["state"]!="ranked" or row["submitter"]==actor:
        raise DomainError(409,"An independent specialist must confirm a ranked outline")
    shape=conn.execute(
        "SELECT * FROM shape_neighbors WHERE search_id=%s AND candidate=%s",(key,entry.candidate),
    ).fetchone()
    if shape is None or not shape["within_thickness"] or shape["similarity"]<0.96:
        raise DomainError(409,"Shape and thickness criteria are both required for a paired display")
    if entry.overlay_deviation > 1.2:
        raise DomainError(409,"Physical overlay edge gap must not exceed 1.2 mm")
    pair=conn.execute(
        "INSERT INTO overlay_pairs(search_id,candidate,overlay_deviation,stamp,specialist) "
        "VALUES (%s,%s,%s,%s,%s) RETURNING *",
        (key,entry.candidate,entry.overlay_deviation,entry.stamp,actor),
    ).fetchone()
    conn.execute("UPDATE shape_searches SET state='recorded' WHERE id=%s",(key,))
    return pair
