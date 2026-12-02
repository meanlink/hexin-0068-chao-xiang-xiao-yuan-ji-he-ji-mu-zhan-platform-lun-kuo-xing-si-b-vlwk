from core.errors import DomainError
from domain import neighbors,pieces,representations,searches


def run(conn,key):
    row=searches.find(conn,key,lock=True)
    if row["state"]!="queued":
        raise DomainError(409,"Outline search no longer awaits comparison")
    anchor=pieces.block(conn,row["anchor"])
    base=representations.embed(conn,anchor)
    alternatives={item["code"]:item for item in pieces.catalog(conn) if item["code"]!=anchor["code"]}
    if len(alternatives)<3:
        raise DomainError(409,"At least three registered alternative contour graphs are needed")
    vectors=[representations.embed(conn,block) for block in alternatives.values()]
    rows=[]
    for code,score in neighbors.rank(base,list(alternatives),vectors):
        tolerance=abs(anchor["thickness_mm"]-alternatives[code]["thickness_mm"])<=0.6
        row=conn.execute(
            "INSERT INTO shape_neighbors(search_id,candidate,similarity,within_thickness) VALUES (%s,%s,%s,%s) RETURNING *",
            (key,code,score,tolerance),
        ).fetchone()
        rows.append(row)
    conn.execute("UPDATE shape_searches SET state='ranked' WHERE id=%s",(key,))
    return {"search_id":key,"candidates":len(rows),"embedding_features":int(base.size),"nearest":rows[0]}
