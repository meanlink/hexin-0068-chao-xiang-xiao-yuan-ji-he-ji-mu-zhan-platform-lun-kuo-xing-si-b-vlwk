CREATE TABLE exhibit_blocks (
    code text PRIMARY KEY,
    label text NOT NULL,
    thickness_mm double precision NOT NULL CHECK(thickness_mm BETWEEN 1 AND 60),
    node_count smallint NOT NULL CHECK(node_count BETWEEN 4 AND 10)
);
CREATE TABLE outline_edges (
    block_code text NOT NULL REFERENCES exhibit_blocks(code),
    vertex_a smallint NOT NULL,
    vertex_b smallint NOT NULL,
    stride double precision NOT NULL CHECK(stride BETWEEN 1 AND 1000),
    CHECK(vertex_a>=0 AND vertex_b>vertex_a AND vertex_b<10),
    PRIMARY KEY(block_code,vertex_a,vertex_b)
);
