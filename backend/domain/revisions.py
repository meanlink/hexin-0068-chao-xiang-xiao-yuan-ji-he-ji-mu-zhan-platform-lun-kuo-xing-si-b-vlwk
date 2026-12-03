from psycopg.types.json import Jsonb

EPOCH_ROW = "SELECT value FROM outline_epoch WHERE id=1"


def lock_epoch(conn):
    """Serialize outline mutations, stamping and search finalization.

    Every handler that reads or writes outline state for validity or
    snapshot purposes takes this row lock first, so retrace, stamping and
    worker finalization are processed in the order they enter the ledger.
    """
    return conn.execute(EPOCH_ROW + " FOR UPDATE").fetchone()["value"]


def current_epoch(conn):
    return conn.execute(EPOCH_ROW).fetchone()["value"]


def bump_epoch(conn):
    row = conn.execute(
        "UPDATE outline_epoch SET value=value+1 WHERE id=1 RETURNING value"
    ).fetchone()
    return row["value"]


def at(conn, code, epoch):
    """Outline revision of a block in force at the given ledger epoch."""
    return conn.execute(
        "SELECT * FROM outline_revisions WHERE block_code=%s AND epoch<=%s "
        "ORDER BY epoch DESC LIMIT 1",
        (code, epoch),
    ).fetchone()


def record(conn, code, revision, epoch, thickness_mm, node_count, edges, kind):
    conn.execute(
        "INSERT INTO outline_revisions(block_code,revision,epoch,thickness_mm,node_count,edges,kind) "
        "VALUES (%s,%s,%s,%s,%s,%s,%s)",
        (code, revision, epoch, thickness_mm, node_count, Jsonb(edges), kind),
    )
