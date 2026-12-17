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

COMMIT;