CREATE SCHEMA IF NOT EXISTS dds;

-- hubs

CREATE TABLE IF NOT EXISTS dds.hub_post (
    post_hk    BYTEA     PRIMARY KEY,       -- MD5(id)
    post_bk    INTEGER   NOT NULL UNIQUE,   -- business key
    load_dt    TIMESTAMP NOT NULL,
    record_src TEXT      NOT NULL
);

CREATE TABLE IF NOT EXISTS dds.hub_user (
    user_hk    BYTEA     PRIMARY KEY,       -- MD5(user_id)
    user_bk    INTEGER   NOT NULL UNIQUE,   -- business key
    load_dt    TIMESTAMP NOT NULL,
    record_src TEXT      NOT NULL
);

-- links

CREATE TABLE IF NOT EXISTS dds.link_post_user (
    post_user_hk BYTEA     PRIMARY KEY,     -- MD5(post_hk || user_hk)
    post_hk      BYTEA     NOT NULL REFERENCES dds.hub_post(post_hk),
    user_hk      BYTEA     NOT NULL REFERENCES dds.hub_user(user_hk),
    load_dt      TIMESTAMP NOT NULL,
    record_src   TEXT      NOT NULL
);

-- satellites

CREATE TABLE IF NOT EXISTS dds.sat_post (
    post_hk     BYTEA     NOT NULL REFERENCES dds.hub_post(post_hk),
    load_dt     TIMESTAMP NOT NULL,
    load_end_dt TIMESTAMP,                  -- NULL = current record
    record_src  TEXT      NOT NULL,
    hash_diff   BYTEA     NOT NULL,         -- MD5(title || body) for change detection
    title       TEXT      NOT NULL,
    body        TEXT      NOT NULL,
    PRIMARY KEY (post_hk, load_dt)
);

CREATE INDEX IF NOT EXISTS idx_sat_post_active
    ON dds.sat_post (post_hk)
    WHERE load_end_dt IS NULL;
