from core.errors import DomainError
from domain import neighbors,pieces,representations,revisions,searches


def run(conn,key):
    revisions.lock_epoch(conn)
    row=searches.find(conn,key,lock=True)
    if row["state"]!="queued":
        raise DomainError(409,"Outline search no longer awaits comparison")
    epoch=row["accept_epoch"]
    anchor=revisions.at(conn,row["anchor"],epoch)
    if anchor is None:
        raise DomainError(409,"Outline history is incomplete for the anchor block")
    current={item["code"]:item for item in pieces.catalog(conn)}
    alternatives={code:item for code,item in current.items() if code!=row["anchor"]}
    if len(alternatives)<3:
        raise DomainError(409,"At least three registered alternative contour graphs are needed")
    snapshots={}
    for code in alternatives:
        snap=revisions.at(conn,code,epoch)
        if snap is None:
            raise DomainError(409,"Outline history is incomplete for a candidate block")
        snapshots[code]=snap
    base=representations.embed(anchor["node_count"],anchor["edges"])
    codes=list(alternatives)
    vectors=[representations.embed(snapshots[code]["node_count"],snapshots[code]["edges"]) for code in codes]
    anchor_fresh=current[row["anchor"]]["outline_revision"]==anchor["revision"]
    rows=[]
    for code,score in neighbors.rank(base,codes,vectors):
        tolerance=abs(anchor["thickness_mm"]-snapshots[code]["thickness_mm"])<=0.6
        fresh=anchor_fresh and alternatives[code]["outline_revision"]==snapshots[code]["revision"]
        row=conn.execute(
            "INSERT INTO shape_neighbors(search_id,candidate,similarity,within_thickness,eligible) VALUES (%s,%s,%s,%s,%s) RETURNING *",
            (key,code,score,tolerance,fresh),
        ).fetchone()
        rows.append(row)
    conn.execute(
        "UPDATE shape_searches SET state=%s WHERE id=%s",("ranked" if anchor_fresh else "voided",key),
    )
    return {"search_id":key,"candidates":len(rows),"embedding_features":int(base.size),"nearest":rows[0]}
