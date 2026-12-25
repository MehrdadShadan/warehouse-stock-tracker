"""Fills the database with a small invented warehouse, so there is something to see."""

from datetime import datetime, timedelta

import tracker

PRODUCTS = [
    ("BOX-S", "Small boxes", 500),
    ("BOX-L", "Large boxes", 200),
    ("TAPE", "Packing tape", 300),
    ("WRAP", "Stretch wrap", 100),
    ("LABEL", "Shipping labels", 1000),
]
LOCATIONS = ["DOCK", "A-01-1", "A-01-2", "A-02-1", "B-01-1", "B-01-2"]


def load(db):
    if db.execute("SELECT 1 FROM products").fetchone():
        raise tracker.WarehouseError("The database already has data. Delete warehouse.db first.")

    for product in PRODUCTS:
        tracker.add_product(db, *product)
    for code in LOCATIONS:
        tracker.add_location(db, code)

    def days_ago(days):
        return datetime.now() - timedelta(days=days)

    tracker.receive_pallet(db, "PAL-001", "BOX-S", 600, "DOCK", days_ago(20))
    tracker.receive_pallet(db, "PAL-002", "BOX-L", 250, "DOCK", days_ago(18))
    tracker.receive_pallet(db, "PAL-003", "TAPE", 400, "DOCK", days_ago(15))
    tracker.receive_pallet(db, "PAL-004", "WRAP", 80, "B-01-2", days_ago(45))
    tracker.receive_pallet(db, "PAL-005", "LABEL", 1500, "DOCK", days_ago(10))
    tracker.receive_pallet(db, "PAL-006", "BOX-S", 300, "DOCK", days_ago(5))

    tracker.move_pallet(db, "PAL-001", "A-01-1", days_ago(19))
    tracker.move_pallet(db, "PAL-002", "A-01-2", days_ago(17))
    tracker.move_pallet(db, "PAL-003", "A-02-1", days_ago(14))
    tracker.move_pallet(db, "PAL-005", "B-01-1", days_ago(9))

    tracker.ship(db, "PAL-001", 250, days_ago(7))
    tracker.ship(db, "PAL-002", 100, days_ago(6))
    tracker.ship(db, "PAL-003", 150, days_ago(3))
    tracker.ship(db, "PAL-005", 200, days_ago(1))
