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

COMMIT;