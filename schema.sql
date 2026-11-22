-- schema.sql
-- SpaceX: launches, payloads, and launch-site change requests waiting for staff.

CREATE TABLE IF NOT EXISTS launches (
    mission_id  TEXT PRIMARY KEY,
    customer    TEXT NOT NULL,
    vehicle     TEXT NOT NULL,
    status      TEXT NOT NULL,
    launch_site TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS payloads (
    name            TEXT PRIMARY KEY,
    mass_kg         REAL NOT NULL,
    slots_available INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS change_requests (
    number          INTEGER PRIMARY KEY AUTOINCREMENT,
    mission_id      TEXT NOT NULL,
    new_launch_site TEXT NOT NULL,
    status          TEXT NOT NULL DEFAULT 'waiting'
);

INSERT OR IGNORE INTO launches (mission_id, customer, vehicle, status, launch_site) VALUES
    ('SX-101', 'Orbital Relay Corp', 'Falcon 9', 'scheduled', 'LC-39A'),
    ('SX-102', 'Helios Imaging', 'Falcon 9', 'integration', 'SLC-40'),
    ('SX-103', 'Polaris SatCom', 'Falcon Heavy', 'completed', 'LC-39A'),
    ('SX-104', 'Aether Weather', 'Falcon 9', 'scheduled', 'SLC-4E'),
    ('SX-105', 'Kestrel DeepSpace', 'Falcon Heavy', 'integration', 'LC-39A'),
    ('SX-106', 'Mariner Telecom', 'Falcon 9', 'completed', 'SLC-40');

INSERT OR IGNORE INTO payloads (name, mass_kg, slots_available) VALUES
    ('Starlink Batch 12-4', 16500.0, 2),
    ('Helios SAR-2', 4200.0, 0),
    ('Polaris GEO-1', 6400.0, 1),
    ('Aether MetSat-7', 2850.0, 3),
    ('Kestrel Lunar Probe', 8900.0, 0),
    ('Mariner IoT-9', 5100.0, 4);