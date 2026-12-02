CREATE TABLE overlay_pairs (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    search_id bigint NOT NULL UNIQUE,
    candidate text NOT NULL,
    overlay_deviation double precision NOT NULL CHECK(overlay_deviation BETWEEN 0 AND 20),
    stamp text NOT NULL UNIQUE,
    specialist bigint NOT NULL REFERENCES users(id),
    recorded_at timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY(search_id,candidate) REFERENCES shape_neighbors(search_id,candidate)
);
