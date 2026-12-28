BEGIN;

ALTER TABLE analysis_sessions
    ADD COLUMN arms_score NUMERIC(5,2) CHECK (arms_score BETWEEN 0 AND 100),
    ADD COLUMN legs_score NUMERIC(5,2) CHECK (legs_score BETWEEN 0 AND 100),
    ADD COLUMN core_score NUMERIC(5,2) CHECK (core_score BETWEEN 0 AND 100);

CREATE TABLE feedback_notes(
    id  bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    session_id bigint NOT NULL REFERENCES analysis_sessions(id) ON DELETE CASCADE,
    second integer NOT NULL CHECK (second >= 0),
    joint   text    NOT NULL,
    error   NUMERIC(5, 2)   NOT NULL,
    message text    NOT NULL
);

CREATE UNIQUE INDEX feedback_notes_idx ON feedback_notes(session_id, second);


COMMIT;