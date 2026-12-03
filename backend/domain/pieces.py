from core.errors import DomainError


def block(conn,code):
    row=conn.execute("SELECT * FROM exhibit_blocks WHERE code=%s",(code,)).fetchone()
    if row is None:
        raise DomainError(404,"Geometry display block not found")
    return row


def lock_block(conn,code):
    row=conn.execute("SELECT * FROM exhibit_blocks WHERE code=%s FOR UPDATE",(code,)).fetchone()
    if row is None:
        raise DomainError(404,"Geometry display block not found")
    return row


def edges(conn,code):
    return conn.execute("SELECT * FROM outline_edges WHERE block_code=%s ORDER BY vertex_a,vertex_b",(code,)).fetchall()


def marks(conn,code):
    return conn.execute(
        "SELECT * FROM outline_marks WHERE block_code=%s ORDER BY vertex_a,vertex_b,offset_stride",(code,)
    ).fetchall()


def outline_snapshot(conn,code):
    row=block(conn,code)
    return {
        "code":row["code"],
        "revision":row["outline_revision"],
        "thickness_mm":row["thickness_mm"],
        "node_count":row["node_count"],
        "edges":edges(conn,code),
        "marks":marks(conn,code),
    }


def catalog(conn):
    return conn.execute("SELECT * FROM exhibit_blocks ORDER BY code").fetchall()
