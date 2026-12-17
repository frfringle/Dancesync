-- Dancesync schema (dev). Later this gets replaced by migrations (Alembic).
BEGIN;

CREATE TABLE users (
    id           bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email        text        NOT NULL,
    display_name text        NOT NULL,
    created_at   timestamptz NOT NULL DEFAULT now()
);

-- Case-insensitive uniqueness: Jo@x.com and jo@x.com are the same person.
CREATE UNIQUE INDEX users_email_lower_uniq ON users (lower(email));

-- videos and analysis_sessions go here
CREATE TABLE videos(
    id  bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id bigint NOT NULL REFERENCES users(id) ON DELETE CASCADE, --cascade because if a person is no longer a user, their videos have no purpose being stored anymore
    source text NOT NULL CHECK (source = 'youtube' OR source = 'upload'),
    source_url  text,
    storage_key text NOT NULL UNIQUE,
    duration_s NUMERIC(8, 3) NOT NULL CHECK (duration_s > 0),
    created_at   timestamptz NOT NULL DEFAULT now(),
    CHECK ((source = 'youtube') = (source_url IS NOT NULL))
);
CREATE INDEX videos_user_id_idx ON videos(user_id);

CREATE TABLE analysis_sessions(
    id  bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id bigint NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    reference_video_id bigint NOT NULL REFERENCES videos(id) ON DELETE CASCADE, -- if video no longer exists, the analysis history isnt relevant because you dont know what its analyzing anymore
    practice_video_id bigint  NOT NULL REFERENCES videos(id) ON DELETE CASCADE,
    status  text    NOT NULL DEFAULT 'pending' CHECK (status in ('pending', 'processing', 'done', 'failed')),
    ref_start_s NUMERIC(8,3) NOT NULL CHECK (ref_start_s >= 0) DEFAULT 0,
    practice_start_s    NUMERIC(8,3) NOT NULL CHECK (practice_start_s >= 0) DEFAULT 0,
    ref_end_s NUMERIC(8,3)  CHECK (ref_end_s > ref_start_s),
    audio_sync_confidence NUMERIC(4,3) CHECK (audio_sync_confidence BETWEEN 0 AND 1),
    target_dancer_index smallint CHECK (target_dancer_index >= 0),
    overall_score   NUMERIC(5,2) CHECK (overall_score BETWEEN 0 AND 100),
    grade   text    CHECK (grade in ('S', 'A', 'B', 'C', 'D')),
    error_message   text,
    created_at  timestamptz NOT NULL DEFAULT now(),
    completed_at    timestamptz,
    CHECK (NOT (status = 'done') OR (overall_score IS NOT NULL AND grade IS NOT NULL)),
    CHECK (NOT (status = 'failed') OR (error_message IS NOT NULL)),
    CHECK (practice_video_id != reference_video_id)
);

CREATE INDEX analysis_session_rv_idx ON analysis_sessions(reference_video_id);
CREATE INDEX analysis_session_pv_idx ON analysis_sessions(practice_video_id);
CREATE INDEX analysis_session_u_idx ON analysis_sessions(user_id, created_at DESC);



COMMIT;