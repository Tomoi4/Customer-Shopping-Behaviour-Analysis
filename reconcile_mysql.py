"""Insert only missing source rows and verify the full MySQL table."""

import argparse
import csv
import os

import pymysql

from shopping_data import CSV_PATH


COLUMNS = (
    "customer_id", "age", "gender", "item_purchased", "category", "purchase_amount_usd",
    "location", "size", "color", "season", "review_rating", "subscription_status",
    "shipping_type", "discount_applied", "promo_code_used", "previous_purchases",
    "payment_method", "frequency_of_purchases",
)


def connect():
    return pymysql.connect(
        host=os.environ.get("SHOPPING_DB_HOST", "localhost"),
        port=int(os.environ.get("SHOPPING_DB_PORT", "3306")),
        user=os.environ["SHOPPING_DB_USER"],
        password=os.environ["SHOPPING_DB_PASSWORD"],
        database=os.environ.get("SHOPPING_DB_NAME", "customer_behaviour"),
        connect_timeout=5,
    )


def source_rows():
    with CSV_PATH.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source)
        next(reader)
        rows = {}
        for row in reader:
            for index in (0, 1, 5, 15):
                row[index] = int(row[index])
            row[10] = float(row[10]) if row[10] else None
            if row[0] in rows:
                raise ValueError("Duplicate customer ID in CSV")
            rows[row[0]] = tuple(row)
        return rows


def checked_rows(cursor, select, expected):
    cursor.execute(select)
    records = cursor.fetchall()
    rows = {row[0]: row for row in records}
    if len(rows) != len(records) or any(expected.get(key) != row for key, row in rows.items()):
        raise ValueError("Existing rows have duplicate IDs or differ from the source")
    return rows


def reconcile(apply):
    expected = source_rows()
    fields = ", ".join(COLUMNS)
    select = f"SELECT {fields} FROM cust_shop FOR UPDATE"
    with connect() as connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT ENGINE FROM information_schema.TABLES "
                    "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'cust_shop'"
                )
                if cursor.fetchone() != ("InnoDB",):
                    raise ValueError("Reconciliation requires an existing InnoDB table")
                connection.rollback()
                cursor.execute("SET TRANSACTION ISOLATION LEVEL SERIALIZABLE")
                connection.begin()
                existing = checked_rows(cursor, select, expected)
                missing = [expected[key] for key in expected.keys() - existing.keys()]
                print(f"Source rows: {len(expected)}. Existing rows: {len(existing)}. Missing rows: {len(missing)}.")
                if apply and missing:
                    placeholders = ", ".join(["%s"] * len(COLUMNS))
                    cursor.executemany(
                        f"INSERT INTO cust_shop ({fields}) VALUES ({placeholders})", missing
                    )
                if apply:
                    if checked_rows(cursor, select, expected) != expected:
                        raise ValueError("Post-insert comparison failed")
                    connection.commit()
                    print(f"Verified and committed {len(expected)} rows.")
                else:
                    connection.rollback()
        except Exception:
            connection.rollback()
            raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Commit missing rows after verification.")
    reconcile(parser.parse_args().apply)
