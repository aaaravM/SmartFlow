CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR UNIQUE NOT NULL,
    username VARCHAR UNIQUE NOT NULL,
    hashed_password VARCHAR NOT NULL,
    full_name VARCHAR,
    is_active BOOLEAN DEFAULT TRUE,
    is_premium BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP
);

CREATE TABLE user_settings (
    id SERIAL PRIMARY KEY,
    user_id INTEGER UNIQUE REFERENCES users(id),
    training_mode VARCHAR DEFAULT 'light',
    confidence_threshold FLOAT DEFAULT 0.8,
    context_mode VARCHAR DEFAULT 'active',
    auto_format_tables BOOLEAN DEFAULT TRUE,
    code_syntax_highlighting BOOLEAN DEFAULT TRUE,
    json_pretty_print BOOLEAN DEFAULT TRUE,
    url_hyperlinks BOOLEAN DEFAULT TRUE,
    dark_mode BOOLEAN DEFAULT TRUE,
    animations BOOLEAN DEFAULT TRUE,
    sound_effects BOOLEAN DEFAULT FALSE,
    notifications_transforms BOOLEAN DEFAULT TRUE,
    notifications_macros BOOLEAN DEFAULT TRUE,
    notifications_models BOOLEAN DEFAULT TRUE,
    save_history BOOLEAN DEFAULT TRUE,
    usage_analytics BOOLEAN DEFAULT FALSE,
    cloud_sync BOOLEAN DEFAULT FALSE,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE transforms (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    content_type VARCHAR NOT NULL,
    target_app VARCHAR NOT NULL,
    transform_type VARCHAR NOT NULL,
    original_content TEXT,
    transformed_content TEXT,
    confidence FLOAT,
    ml_version VARCHAR,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE sessions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    access_token VARCHAR UNIQUE,
    refresh_token VARCHAR UNIQUE,
    device_info JSON,
    ip_address VARCHAR,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP,
    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

CREATE TABLE ml_metrics (
    id SERIAL PRIMARY KEY,
    model_name VARCHAR NOT NULL,
    model_version VARCHAR NOT NULL,
    accuracy FLOAT,
    precision FLOAT,
    recall FLOAT,
    f1_score FLOAT,
    inference_time_ms FLOAT,
    total_predictions INTEGER DEFAULT 0,
    correct_predictions INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_transforms_user_id ON transforms(user_id);
CREATE INDEX idx_transforms_created_at ON transforms(created_at);
CREATE INDEX idx_sessions_user_id ON sessions(user_id);
CREATE INDEX idx_sessions_access_token ON sessions(access_token);