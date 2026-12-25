-- The four tables of the warehouse database.

-- What we store. min_stock is the level where we should reorder.
CREATE TABLE IF NOT EXISTS products (
    id        INTEGER PRIMARY KEY,
    sku       TEXT NOT NULL UNIQUE,
    name      TEXT NOT NULL,
    min_stock INTEGER NOT NULL DEFAULT 0 CHECK (min_stock >= 0)
);

-- Where a pallet can stand, for example A-01-1 (aisle, rack, level).
CREATE TABLE IF NOT EXISTS locations (
    id   INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE
);

-- Each pallet holds one product and stands in one location.
CREATE TABLE IF NOT EXISTS pallets (
    id           INTEGER PRIMARY KEY,
    label        TEXT NOT NULL UNIQUE,
    product_id   INTEGER NOT NULL REFERENCES products (id),
    location_id  INTEGER NOT NULL REFERENCES locations (id),
    quantity     INTEGER NOT NULL CHECK (quantity >= 0),
    last_scanned TEXT NOT NULL
);

-- The history: every time something comes in, moves or goes out.
CREATE TABLE IF NOT EXISTS movements (
    id          INTEGER PRIMARY KEY,
    pallet_id   INTEGER NOT NULL REFERENCES pallets (id),
    type        TEXT NOT NULL CHECK (type IN ('IN', 'MOVE', 'OUT')),
    quantity    INTEGER NOT NULL CHECK (quantity > 0),
    location_id INTEGER NOT NULL REFERENCES locations (id),
    happened_at TEXT NOT NULL
);
