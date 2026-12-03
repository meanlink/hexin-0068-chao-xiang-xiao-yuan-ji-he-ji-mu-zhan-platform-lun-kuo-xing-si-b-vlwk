import math

from core.errors import DomainError
from domain import laplacian, pieces, revisions


def submit(conn, code, body, actor):
    revisions.lock_epoch(conn)
    block = pieces.lock_block(conn, code)
    structural, marks, corners = _structure(body)
    thickness = body.thickness_mm if body.thickness_mm is not None else block["thickness_mm"]
    cosmetic = (
        thickness == block["thickness_mm"]
        and _isomorphic(_graph(pieces.edges(conn, code)), _graph(structural))
    )
    if cosmetic:
        _replace(conn, code, structural, marks)
        revision = block["outline_revision"]
        conn.execute(
            "INSERT INTO retrace_events(block_code,classification,revision,actor) VALUES (%s,'cosmetic',%s,%s)",
            (code, revision, actor),
        )
        return {
            "block": code, "classification": "cosmetic", "revision": revision,
            "epoch": revisions.current_epoch(conn), "voided_searches": 0, "stale_combinations": 0,
        }

    epoch = revisions.bump_epoch(conn)
    revision = block["outline_revision"] + 1
    _replace(conn, code, structural, marks)
    conn.execute(
        "UPDATE exhibit_blocks SET thickness_mm=%s,node_count=%s,outline_revision=%s WHERE code=%s",
        (thickness, corners, revision, code),
    )
    revisions.record(conn, code, revision, epoch, thickness, corners, structural, "retrace")
    voided = conn.execute(
        "UPDATE shape_searches SET state='voided' WHERE anchor=%s AND state='ranked' RETURNING id",
        (code,),
    ).fetchall()
    if voided:
        conn.execute(
            "UPDATE shape_neighbors SET eligible=false WHERE search_id = ANY(%s)",
            ([row["id"] for row in voided],),
        )
    staled = conn.execute(
        "UPDATE shape_neighbors n SET eligible=false FROM shape_searches s "
        "WHERE n.search_id=s.id AND s.state='ranked' AND n.candidate=%s RETURNING n.candidate",
        (code,),
    ).fetchall()
    conn.execute(
        "INSERT INTO retrace_events(block_code,classification,revision,actor) VALUES (%s,'substantive',%s,%s)",
        (code, revision, actor),
    )
    return {
        "block": code, "classification": "substantive", "revision": revision,
        "epoch": epoch, "voided_searches": len(voided),
        "stale_combinations": len(staled),
    }


def _structure(body):
    """Contract declared survey marks, returning structural edges, marks and corner count."""
    edges = {}
    for edge in body.edges:
        a, b = sorted((edge.vertex_a, edge.vertex_b))
        if a == b:
            raise DomainError(409, "Outline edges need two distinct vertices")
        if (a, b) in edges:
            raise DomainError(409, "Duplicate outline edge")
        edges[(a, b)] = float(edge.stride)
    survey = set(body.survey_vertices)
    vertices = {vertex for pair in edges for vertex in pair}
    if survey - vertices:
        raise DomainError(409, "Survey marks must sit on submitted vertices")

    records, pair_of, adjacent = {}, {}, {vertex: set() for vertex in vertices}
    for index, ((a, b), stride) in enumerate(edges.items()):
        records[index] = [a, b, stride, []]
        pair_of[(a, b)] = index
        adjacent[a].add(index)
        adjacent[b].add(index)
    counter = len(records)
    for mark in survey:
        found = [records[key] for key in adjacent[mark]]
        if len(found) != 2:
            raise DomainError(409, "Each survey mark needs exactly two adjoining segments")
        first, second = found
        if first[0] == mark:
            _flip(first)
        if second[1] == mark:
            _flip(second)
        p, q = first[0], second[1]
        if p == q:
            raise DomainError(409, "Survey marks cannot close a loop on a single corner")
        merged = [p, q, first[2] + second[2],
                  sorted(first[3] + [first[2]] + [first[2] + m for m in second[3]])]
        for old in (first, second):
            key = (min(old[0], old[1]), max(old[0], old[1]))
            edge_id = pair_of.pop(key)
            adjacent[old[0]].discard(edge_id)
            adjacent[old[1]].discard(edge_id)
            del records[edge_id]
        key = (min(p, q), max(p, q))
        if key in pair_of:
            raise DomainError(409, "Survey marks collide with an existing straight edge")
        pair_of[key] = counter
        records[counter] = merged
        adjacent[p].add(counter)
        adjacent[q].add(counter)
        counter += 1

    structural, marks, corners = [], [], set()
    for p, q, stride, offsets in records.values():
        a, b = min(p, q), max(p, q)
        structural.append({"vertex_a": a, "vertex_b": b, "stride": stride})
        marks.extend(
            {"vertex_a": a, "vertex_b": b, "offset_stride": offset if p == a else stride - offset}
            for offset in offsets
        )
        corners.update((a, b))
    if corners != set(range(len(corners))):
        raise DomainError(409, "Corner vertices must be numbered from 0 without gaps")
    if not 4 <= len(corners) <= 10:
        raise DomainError(409, "Outline needs between 4 and 10 corners")
    laplacian.spectrum(len(corners), structural)
    structural.sort(key=lambda edge: (edge["vertex_a"], edge["vertex_b"]))
    marks.sort(key=lambda mark: (mark["vertex_a"], mark["vertex_b"], mark["offset_stride"]))
    return structural, marks, len(corners)


def _flip(edge):
    edge[0], edge[1] = edge[1], edge[0]
    edge[3] = [edge[2] - offset for offset in edge[3]]


def _graph(rows):
    graph = {}
    for row in rows:
        a, b, stride = row["vertex_a"], row["vertex_b"], float(row["stride"])
        graph.setdefault(a, {})[b] = stride
        graph.setdefault(b, {})[a] = stride
    return graph


def _isomorphic(one, two):
    """Length-preserving graph isomorphism: renumbering never changes the outline."""
    if len(one) != len(two):
        return False

    def signature(graph, vertex):
        return len(graph[vertex]), tuple(sorted(graph[vertex].values()))

    choices = {v: [w for w in two if signature(two, w) == signature(one, v)] for v in one}
    if any(not options for options in choices.values()):
        return False
    order = sorted(one, key=lambda v: len(choices[v]))
    mapping, used = {}, set()

    def place(index):
        if index == len(order):
            return True
        v = order[index]
        for w in choices[v]:
            if w in used:
                continue
            if all(
                (u in one[v]) == (mapping[u] in two[w])
                and (u not in one[v] or math.isclose(one[v][u], two[w][mapping[u]], rel_tol=1e-9, abs_tol=1e-9))
                for u in mapping
            ):
                mapping[v] = w
                used.add(w)
                if place(index + 1):
                    return True
                del mapping[v]
                used.discard(w)
        return False

    return place(0)


def _replace(conn, code, structural, marks):
    conn.execute("DELETE FROM outline_marks WHERE block_code=%s", (code,))
    conn.execute("DELETE FROM outline_edges WHERE block_code=%s", (code,))
    for edge in structural:
        conn.execute(
            "INSERT INTO outline_edges(block_code,vertex_a,vertex_b,stride) VALUES (%s,%s,%s,%s)",
            (code, edge["vertex_a"], edge["vertex_b"], edge["stride"]),
        )
    for mark in marks:
        conn.execute(
            "INSERT INTO outline_marks(block_code,vertex_a,vertex_b,offset_stride) VALUES (%s,%s,%s,%s)",
            (code, mark["vertex_a"], mark["vertex_b"], mark["offset_stride"]),
        )
