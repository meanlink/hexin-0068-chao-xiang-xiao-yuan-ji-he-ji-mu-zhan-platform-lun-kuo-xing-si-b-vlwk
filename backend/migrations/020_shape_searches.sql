CREATE TABLE shape_searches (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    anchor text NOT NULL REFERENCES exhibit_blocks(code),
    submitter bigint NOT NULL REFERENCES users(id),
    state text NOT NULL DEFAULT 'queued' CHECK(state IN ('queued','ranked','recorded')),
    job_id bigint REFERENCES jobs(id)
);
CREATE TABLE shape_neighbors (
    search_id bigint NOT NULL REFERENCES shape_searches(id),
    candidate text NOT NULL REFERENCES exhibit_blocks(code),
    similarity double precision NOT NULL CHECK(similarity BETWEEN 0 AND 1),
    within_thickness boolean NOT NULL,
    PRIMARY KEY(search_id,candidate)
);
