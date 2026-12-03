from psycopg.types.json import Jsonb


def seed(conn):
    square=((0,1,20),(1,2,20),(2,3,20),(0,3,20))
    for code,label,depth,edges in (
        ("BASE-U","展台浅方框",5,square),
        ("THICK-A","厚底方框",13,square),
        ("THIN-B","薄底方框",5.2,square),
        ("DIAG-X","对角加筋框",5.1,(*square,(0,2,35))),
        ("SPAN-Y","一侧开窗板",5.0,((0,1,18),(1,2,45),(2,3,18))),
    ):
        conn.execute(
            "INSERT INTO exhibit_blocks(code,label,thickness_mm,node_count) VALUES (%s,%s,%s,4) ON CONFLICT DO NOTHING",
            (code,label,depth),
        )
        for a,b,stride in edges:
            conn.execute(
                "INSERT INTO outline_edges(block_code,vertex_a,vertex_b,stride) VALUES (%s,%s,%s,%s) ON CONFLICT DO NOTHING",
                (code,a,b,stride),
            )
        payload=[{"vertex_a":a,"vertex_b":b,"stride":float(stride)} for a,b,stride in edges]
        conn.execute(
            "INSERT INTO outline_revisions(block_code,revision,epoch,thickness_mm,node_count,edges,kind) "
            "VALUES (%s,1,0,%s,4,%s,'baseline') ON CONFLICT DO NOTHING",
            (code,depth,Jsonb(payload)),
        )
