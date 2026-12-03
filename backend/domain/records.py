from domain import pieces,searches


def contour(conn,code):
    return {"block":pieces.block(conn,code),"edges":pieces.edges(conn,code),"marks":pieces.marks(conn,code)}


def result(conn,key):
    head=searches.find(conn,key)
    options=conn.execute(
        "SELECT * FROM shape_neighbors WHERE search_id=%s ORDER BY similarity DESC,candidate",(key,),
    ).fetchall()
    proof=conn.execute("SELECT * FROM overlay_pairs WHERE search_id=%s",(key,)).fetchone()
    return {"search":head,"similarities":options,"pair_record":proof}
