CREATE TABLE outline_epoch (
    id smallint PRIMARY KEY,
    value bigint NOT NULL
);
INSERT INTO outline_epoch(id, value) VALUES (1, 0);

ALTER TABLE exhibit_blocks ADD COLUMN outline_revision integer NOT NULL DEFAULT 1;

CREATE TABLE outline_marks (
    block_code text NOT NULL REFERENCES exhibit_blocks(code),
    vertex_a smallint NOT NULL,
    vertex_b smallint NOT NULL,
    offset_stride double precision NOT NULL CHECK(offset_stride > 0),
    PRIMARY KEY(block_code, vertex_a, vertex_b, offset_stride),
    FOREIGN KEY(block_code, vertex_a, vertex_b) REFERENCES outline_edges(block_code, vertex_a, vertex_b)
);

CREATE TABLE outline_revisions (
    block_code text NOT NULL REFERENCES exhibit_blocks(code),
    revision integer NOT NULL,
    epoch bigint NOT NULL,
    thickness_mm double precision NOT NULL,
    node_count smallint NOT NULL,
    edges jsonb NOT NULL,
    kind text NOT NULL CHECK(kind IN ('baseline', 'retrace')),
    recorded_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY(block_code, revision)
);
INSERT INTO outline_revisions(block_code, revision, epoch, thickness_mm, node_count, edges, kind)
SELECT b.code, 1, 0, b.thickness_mm, b.node_count,
       COALESCE((
           SELECT jsonb_agg(jsonb_build_object('vertex_a', e.vertex_a, 'vertex_b', e.vertex_b, 'stride', e.stride)
                            ORDER BY e.vertex_a, e.vertex_b)
           FROM outline_edges e WHERE e.block_code = b.code
       ), '[]'::jsonb),
       'baseline'
FROM exhibit_blocks b;

ALTER TABLE shape_searches DROP CONSTRAINT shape_searches_state_check;
ALTER TABLE shape_searches ADD CONSTRAINT shape_searches_state_check
    CHECK(state IN ('queued', 'ranked', 'recorded', 'voided'));
ALTER TABLE shape_searches ADD COLUMN accept_epoch bigint NOT NULL DEFAULT 0;

ALTER TABLE shape_neighbors ADD COLUMN eligible boolean NOT NULL DEFAULT true;

ALTER TABLE overlay_pairs ADD COLUMN anchor_revision integer;
ALTER TABLE overlay_pairs ADD COLUMN candidate_revision integer;
ALTER TABLE overlay_pairs ADD COLUMN anchor_outline jsonb;
ALTER TABLE overlay_pairs ADD COLUMN candidate_outline jsonb;

CREATE TABLE retrace_events (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    block_code text NOT NULL REFERENCES exhibit_blocks(code),
    classification text NOT NULL CHECK(classification IN ('cosmetic', 'substantive')),
    revision integer NOT NULL,
    actor bigint NOT NULL REFERENCES users(id),
    recorded_at timestamptz NOT NULL DEFAULT now()
);
