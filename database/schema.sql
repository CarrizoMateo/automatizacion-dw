CREATE TABLE IF NOT EXISTS businesses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    place_id TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    category TEXT,
    zone TEXT,
    address TEXT,
    phone TEXT,
    email TEXT,
    website TEXT,
    instagram TEXT,
    facebook TEXT,
    whatsapp TEXT,
    rating REAL DEFAULT 0,
    reviews_count INTEGER DEFAULT 0,
    opening_hours TEXT,
    is_open_now INTEGER DEFAULT 0,
    photo_url TEXT,
    logo_url TEXT,
    score REAL DEFAULT 0,
    analysis_json TEXT,
    status TEXT DEFAULT 'nuevo',
        -- nuevo | descartado | analizado | demo_creada | publicada | contactado | seguimiento_enviado | interesado | rechazado
    demo_url TEXT,
    screenshot_path TEXT,
    email_sent_count INTEGER DEFAULT 0,
    last_contacted_at TEXT,
    response TEXT,
    observations TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS emails_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    business_id INTEGER NOT NULL,
    email_type TEXT NOT NULL, -- inicial | seguimiento
    subject TEXT,
    body TEXT,
    sent_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (business_id) REFERENCES businesses(id)
);
CREATE TABLE IF NOT EXISTS activities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    business_id INTEGER NOT NULL,
    activity_type TEXT NOT NULL,
    description TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (business_id) REFERENCES businesses(id)
);

CREATE INDEX IF NOT EXISTS idx_activity_business
ON activities(business_id);

CREATE INDEX IF NOT EXISTS idx_status ON businesses(status);
CREATE INDEX IF NOT EXISTS idx_score ON businesses(score);
