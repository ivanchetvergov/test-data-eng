CREATE SCHEMA IF NOT EXISTS stg;

CREATE TABLE IF NOT EXISTS stg.posts (
    id          INTEGER   NOT NULL,
    user_id     INTEGER   NOT NULL,
    title       TEXT      NOT NULL,
    body        TEXT      NOT NULL,
    _load_dt    TIMESTAMP NOT NULL DEFAULT NOW(),
    _source     TEXT      NOT NULL DEFAULT 'jsonplaceholder'
);
