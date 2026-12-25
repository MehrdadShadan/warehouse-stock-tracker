"""The warehouse rules. Every function takes an open database connection."""

import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

SCHEMA = Path(__file__).with_name("schema.sql")


class WarehouseError(Exception):
    """Raised when someone tries to do something the warehouse does not allow."""


def connect(path):
    """Open the database and create the tables if they don't exist yet."""
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row  # lets us write row["name"] instead of row[1]
    db.execute("PRAGMA foreign_keys = ON")  # SQLite ignores foreign keys without this
    db.executescript(SCHEMA.read_text())
    return db


def now_text(when=None):
    """Turn a date into text like 2026-12-25 14:30:00."""
    return (when or datetime.now()).strftime("%Y-%m-%d %H:%M:%S")


# ---------- Finding things ----------


def find_product(db, sku):
    row = db.execute("SELECT * FROM products WHERE sku = ?", (sku,)).fetchone()
    if row is None:
        raise WarehouseError(f"Unknown product: {sku}")
    return row


def find_location(db, code):
    row = db.execute("SELECT * FROM locations WHERE code = ?", (code,)).fetchone()
    if row is None:
        raise WarehouseError(f"Unknown location: {code}")
    return row


def find_pallet(db, label):
    row = db.execute("SELECT * FROM pallets WHERE label = ?", (label,)).fetchone()
    if row is None:
        raise WarehouseError(f"Unknown pallet: {label}")
    return row


# ---------- Changing things ----------
# "with db:" is a transaction: either every step is saved, or none of them.


def add_product(db, sku, name, min_stock):
    with db:
        db.execute(
            "INSERT INTO products (sku, name, min_stock) VALUES (?, ?, ?)",
            (sku, name, min_stock),
        )


def add_location(db, code):
    with db:
        db.execute("INSERT INTO locations (code) VALUES (?)", (code,))


def record_movement(db, pallet_id, kind, quantity, location_id, when):
    db.execute(
        "INSERT INTO movements (pallet_id, type, quantity, location_id, happened_at)"
        " VALUES (?, ?, ?, ?, ?)",
        (pallet_id, kind, quantity, location_id, when),
    )


def receive_pallet(db, label, sku, quantity, location, when=None):
    """A new pallet arrives and is put in a location."""
    if quantity <= 0:
        raise WarehouseError("Quantity must be more than zero")
    product = find_product(db, sku)
    place = find_location(db, location)
    exists = db.execute("SELECT 1 FROM pallets WHERE label = ?", (label,)).fetchone()
    if exists:
        raise WarehouseError(f"Pallet {label} already exists")

    when = now_text(when)
    with db:
        cursor = db.execute(
            "INSERT INTO pallets (label, product_id, location_id, quantity, last_scanned)"
            " VALUES (?, ?, ?, ?, ?)",
            (label, product["id"], place["id"], quantity, when),
        )
        record_movement(db, cursor.lastrowid, "IN", quantity, place["id"], when)


def move_pallet(db, label, new_location, when=None):
    """A forklift takes the pallet to another location."""
    pallet = find_pallet(db, label)
    place = find_location(db, new_location)
    if pallet["quantity"] == 0:
        raise WarehouseError(f"Pallet {label} is empty")
    if pallet["location_id"] == place["id"]:
        raise WarehouseError(f"Pallet {label} is already in {new_location}")

    when = now_text(when)
    with db:
        db.execute(
            "UPDATE pallets SET location_id = ?, last_scanned = ? WHERE id = ?",
            (place["id"], when, pallet["id"]),
        )
        record_movement(db, pallet["id"], "MOVE", pallet["quantity"], place["id"], when)


def ship(db, label, quantity, when=None):
    """Take some or all of the items from a pallet and send them out."""
    pallet = find_pallet(db, label)
    if quantity <= 0:
        raise WarehouseError("Quantity must be more than zero")
    if quantity > pallet["quantity"]:
        raise WarehouseError(f"Pallet {label} has only {pallet['quantity']} items")

    when = now_text(when)
    with db:
        db.execute(
            "UPDATE pallets SET quantity = quantity - ?, last_scanned = ? WHERE id = ?",
            (quantity, when, pallet["id"]),
        )
        record_movement(db, pallet["id"], "OUT", quantity, pallet["location_id"], when)


# ---------- Asking questions ----------


def stock_levels(db):
    """How many items do we have of each product?"""
    return db.execute(
        """
        SELECT p.sku,
               p.name,
               COALESCE(SUM(pa.quantity), 0)              AS in_stock,
               COUNT(CASE WHEN pa.quantity > 0 THEN 1 END) AS pallets,
               p.min_stock
        FROM products AS p
        LEFT JOIN pallets AS pa ON pa.product_id = p.id
        GROUP BY p.id
        ORDER BY p.sku
        """
    ).fetchall()


def low_stock(db):
    """Which products are below their minimum?"""
    return [row for row in stock_levels(db) if row["in_stock"] < row["min_stock"]]


def not_scanned(db, days, today=None):
    """Which pallets has nobody scanned for a while? They may be lost."""
    limit = now_text((today or datetime.now()) - timedelta(days=days))
    return db.execute(
        """
        SELECT pa.label, p.name, l.code AS location, pa.quantity, pa.last_scanned
        FROM pallets AS pa
        JOIN products  AS p ON p.id = pa.product_id
        JOIN locations AS l ON l.id = pa.location_id
        WHERE pa.quantity > 0 AND pa.last_scanned < ?
        ORDER BY pa.last_scanned
        """,
        (limit,),
    ).fetchall()


def history(db, label):
    """Everything that happened to one pallet, oldest first."""
    pallet = find_pallet(db, label)
    return db.execute(
        """
        SELECT m.happened_at, m.type, m.quantity, l.code AS location
        FROM movements AS m
        JOIN locations AS l ON l.id = m.location_id
        WHERE m.pallet_id = ?
        ORDER BY m.happened_at, m.id
        """,
        (pallet["id"],),
    ).fetchall()
