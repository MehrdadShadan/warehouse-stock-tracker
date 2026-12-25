from datetime import datetime

import openpyxl
import pytest

import demo_data
import main
import report
import tracker


@pytest.fixture
def db():
    """A fresh, empty warehouse in memory for every test."""
    db = tracker.connect(":memory:")
    tracker.add_product(db, "BOX", "Boxes", 100)
    tracker.add_location(db, "DOCK")
    tracker.add_location(db, "A-01")
    yield db
    db.close()


def stock_of_box(db):
    return tracker.stock_levels(db)[0]["in_stock"]


def test_receiving_adds_stock(db):
    tracker.receive_pallet(db, "P1", "BOX", 60, "DOCK")
    tracker.receive_pallet(db, "P2", "BOX", 50, "DOCK")
    assert stock_of_box(db) == 110


def test_shipping_removes_stock(db):
    tracker.receive_pallet(db, "P1", "BOX", 60, "DOCK")
    tracker.ship(db, "P1", 25)
    assert stock_of_box(db) == 35


def test_cannot_ship_more_than_the_pallet_has(db):
    tracker.receive_pallet(db, "P1", "BOX", 60, "DOCK")
    with pytest.raises(tracker.WarehouseError, match="only 60"):
        tracker.ship(db, "P1", 61)
    assert stock_of_box(db) == 60  # nothing changed


def test_moving_keeps_stock_and_writes_history(db):
    tracker.receive_pallet(db, "P1", "BOX", 60, "DOCK")
    tracker.move_pallet(db, "P1", "A-01")
    assert stock_of_box(db) == 60
    assert [(r["type"], r["location"]) for r in tracker.history(db, "P1")] == [
        ("IN", "DOCK"),
        ("MOVE", "A-01"),
    ]


def test_same_label_cannot_be_used_twice(db):
    tracker.receive_pallet(db, "P1", "BOX", 60, "DOCK")
    with pytest.raises(tracker.WarehouseError, match="already exists"):
        tracker.receive_pallet(db, "P1", "BOX", 10, "DOCK")


@pytest.mark.parametrize("quantity", [0, -5])
def test_quantity_must_be_positive(db, quantity):
    with pytest.raises(tracker.WarehouseError):
        tracker.receive_pallet(db, "P1", "BOX", quantity, "DOCK")


def test_empty_pallet_cannot_be_moved(db):
    tracker.receive_pallet(db, "P1", "BOX", 60, "DOCK")
    tracker.ship(db, "P1", 60)
    with pytest.raises(tracker.WarehouseError, match="empty"):
        tracker.move_pallet(db, "P1", "A-01")


def test_low_stock_uses_the_minimum(db):
    tracker.receive_pallet(db, "P1", "BOX", 100, "DOCK")
    assert tracker.low_stock(db) == []  # exactly the minimum is still fine
    tracker.ship(db, "P1", 1)
    assert [r["sku"] for r in tracker.low_stock(db)] == ["BOX"]


def test_not_scanned_finds_old_pallets(db):
    tracker.receive_pallet(db, "OLD", "BOX", 10, "DOCK", datetime(2026, 1, 1))
    tracker.receive_pallet(db, "NEW", "BOX", 10, "DOCK", datetime(2026, 2, 20))
    found = tracker.not_scanned(db, 30, today=datetime(2026, 3, 1))
    assert [r["label"] for r in found] == ["OLD"]


def test_pallets_always_match_their_history(tmp_path):
    db = tracker.connect(tmp_path / "demo.db")
    demo_data.load(db)
    wrong = db.execute(
        """
        SELECT pa.label
        FROM pallets AS pa
        JOIN movements AS m ON m.pallet_id = pa.id
        GROUP BY pa.id
        HAVING pa.quantity <> SUM(CASE m.type WHEN 'IN'  THEN m.quantity
                                              WHEN 'OUT' THEN -m.quantity
                                              ELSE 0 END)
        """
    ).fetchall()
    assert wrong == []
    db.close()


def test_excel_report(tmp_path):
    db = tracker.connect(":memory:")
    demo_data.load(db)
    report.save(db, tmp_path / "r.xlsx")
    book = openpyxl.load_workbook(tmp_path / "r.xlsx")
    status = {row[0]: row[5] for row in book["Stock"].iter_rows(min_row=2, values_only=True)}
    assert status["WRAP"] == "LOW"
    assert status["TAPE"] == "LOW"
    assert status["BOX-S"] == "OK"
    assert book["Not scanned"]["A2"].value == "PAL-004"


def test_commands_report_problems_without_crashing(tmp_path, capsys):
    path = str(tmp_path / "w.db")
    assert main.main(["--db", path, "demo"]) == 0
    assert main.main(["--db", path, "ship", "PAL-999", "5"]) == 1
    assert "Unknown pallet: PAL-999" in capsys.readouterr().out
