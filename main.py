"""The commands you type. Run: python main.py --help"""

import argparse
import sys

import demo_data
import report
import tracker


def print_table(rows):
    """Print database rows as a simple table."""
    if not rows:
        print("Nothing to show.")
        return
    headers = rows[0].keys()
    table = [headers] + [[str(value) for value in row] for row in rows]
    widths = [max(len(line[i]) for line in table) for i in range(len(headers))]
    for line in table:
        print("  ".join(text.ljust(width) for text, width in zip(line, widths)).rstrip())


def build_parser():
    parser = argparse.ArgumentParser(description="Warehouse Stock Tracker")
    parser.add_argument("--db", default="warehouse.db", help="database file")
    commands = parser.add_subparsers(dest="command", required=True)

    commands.add_parser("demo", help="load example data")
    commands.add_parser("stock", help="show stock for every product")
    commands.add_parser("low", help="show products below their minimum")

    receive = commands.add_parser("receive", help="a new pallet arrives")
    receive.add_argument("pallet")
    receive.add_argument("sku")
    receive.add_argument("quantity", type=int)
    receive.add_argument("location")

    move = commands.add_parser("move", help="move a pallet")
    move.add_argument("pallet")
    move.add_argument("location")

    ship = commands.add_parser("ship", help="send items out")
    ship.add_argument("pallet")
    ship.add_argument("quantity", type=int)

    past = commands.add_parser("history", help="show what happened to a pallet")
    past.add_argument("pallet")

    missing = commands.add_parser("missing", help="show pallets nobody has scanned")
    missing.add_argument("--days", type=int, default=30)

    excel = commands.add_parser("report", help="save an Excel report")
    excel.add_argument("--file", default="stock_report.xlsx")
    return parser


def run(args, db):
    if args.command == "demo":
        demo_data.load(db)
        print("Example data loaded. Try: python main.py stock")
    elif args.command == "stock":
        print_table(tracker.stock_levels(db))
    elif args.command == "low":
        print_table(tracker.low_stock(db))
    elif args.command == "receive":
        tracker.receive_pallet(db, args.pallet, args.sku, args.quantity, args.location)
        print(f"Received {args.pallet} in {args.location}.")
    elif args.command == "move":
        tracker.move_pallet(db, args.pallet, args.location)
        print(f"Moved {args.pallet} to {args.location}.")
    elif args.command == "ship":
        tracker.ship(db, args.pallet, args.quantity)
        print(f"Shipped {args.quantity} items from {args.pallet}.")
    elif args.command == "history":
        print_table(tracker.history(db, args.pallet))
    elif args.command == "missing":
        print_table(tracker.not_scanned(db, args.days))
    elif args.command == "report":
        report.save(db, args.file)
        print(f"Saved {args.file}.")


def main(argv=None):
    args = build_parser().parse_args(argv)
    db = tracker.connect(args.db)
    try:
        run(args, db)
    except tracker.WarehouseError as problem:
        print(f"Problem: {problem}")
        return 1
    finally:
        db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
