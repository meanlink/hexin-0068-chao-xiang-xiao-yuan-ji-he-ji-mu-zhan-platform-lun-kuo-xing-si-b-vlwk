from core.errors import DomainError


def block(conn,code):
    row=conn.execute("SELECT * FROM exhibit_blocks WHERE code=%s",(code,)).fetchone()
    if row is None:
        raise DomainError(404,"Geometry display block not found")
    return row


def edges(conn,code):
    return conn.execute("SELECT * FROM outline_edges WHERE block_code=%s ORDER BY vertex_a,vertex_b",(code,)).fetchall()


def catalog(conn):
    return conn.execute("SELECT * FROM exhibit_blocks ORDER BY code").fetchall()
