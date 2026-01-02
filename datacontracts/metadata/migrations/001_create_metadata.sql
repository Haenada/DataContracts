-- datasets table: one row per logical dataset
CREATE TABLE IF NOT EXISTS datasets (
    dataset_id SERIAL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now()
);

-- dataset_versions table: one row per version of a dataset
CREATE TABLE IF NOT EXISTS dataset_versions (
    dataset_version_id SERIAL PRIMARY KEY,
    dataset_id INT NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
    version TEXT NOT NULL, -- semantic version
    schema_json JSONB NOT NULL,
    breaking BOOLEAN DEFAULT FALSE,
    status TEXT DEFAULT 'active', -- active | deprecated
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now(),
    UNIQUE(dataset_id, version)
);

-- dataset_tables: physical table mapping
CREATE TABLE IF NOT EXISTS dataset_tables (
    dataset_version_id INT NOT NULL REFERENCES dataset_versions(dataset_version_id) ON DELETE CASCADE,
    table_name TEXT NOT NULL,
    row_count BIGINT DEFAULT 0,
    last_append_at TIMESTAMP WITH TIME ZONE,
    PRIMARY KEY (dataset_version_id, table_name)
);
