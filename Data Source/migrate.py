"""
FoxPro to PostgreSQL migration sandbox.

Pipeline:
  1. build_staging  -> make a loose, all-TEXT staging table
  2. load           -> read the DBF, dump every row into staging as text
  3. build_clean    -> make the typed, strict `patients` table
  4. transform      -> convert text -> real types, row by row, into patients
  5. profile        -> look at the result

Staging accepts anything. The transform is where conversion and
quality control happen, so one bad row can't kill the whole job.
"""

import psycopg2
from datetime import datetime
from dbfread import DBF

# ---- SETTINGS ------------------------------------------------------------
DBF_PATH   = "PATIENTS.DBF"
CODEPAGE   = "cp1252"
DB_NAME    = "legacy_lab"
DB_USER    = "postgres"
DB_PASS    = "onthir"
DB_HOST    = "localhost"
DB_PORT    = 5432
# --------------------------------------------------------------------------


def connect():
    return psycopg2.connect(
        dbname=DB_NAME, user=DB_USER, password=DB_PASS,
        host=DB_HOST, port=DB_PORT,
    )


def build_staging(conn):
    """Drop and recreate the loose staging table. All TEXT on purpose:
    staging must accept the data exactly as it is, mess and all."""
    with conn.cursor() as cur:
        cur.execute("DROP TABLE IF EXISTS staging_patients;")
        cur.execute("""
            CREATE TABLE staging_patients (
                legacy_id   TEXT,
                lastname    TEXT,
                firstname   TEXT,
                dept        TEXT,
                visitdate   TEXT,
                balance     TEXT,
                active      TEXT,
                notes       TEXT,
                was_deleted BOOLEAN
            );
        """)
    conn.commit()
    print("staging_patients table rebuilt")


def load(conn):
    """Read the DBF with the correct code page and load every row as TEXT,
    tagging which ones were soft-deleted in FoxPro. Never converts types
    here, so broken values still get in where we can see them."""
    live = DBF(DBF_PATH, encoding=CODEPAGE, raw=False)
    deleted = DBF(DBF_PATH, encoding=CODEPAGE, raw=False).deleted

    def row(rec, was_deleted):
        return (
            str(rec["PATID"]),
            rec["LASTNAME"], rec["FIRSTNAME"], rec["DEPT"],
            str(rec["VISITDATE"]) if rec["VISITDATE"] else None,
            str(rec["BALANCE"]),
            str(rec["ACTIVE"]),
            rec["NOTES"],
            was_deleted,
        )

    rows = [row(r, False) for r in live] + [row(r, True) for r in deleted]

    with conn.cursor() as cur:
        cur.executemany("""
            INSERT INTO staging_patients
            (legacy_id, lastname, firstname, dept, visitdate,
             balance, active, notes, was_deleted)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, rows)
    conn.commit()
    print(f"loaded {len(rows)} rows ({len(rows)-len(deleted)} live, {len(deleted)} deleted)")


def build_clean(conn):
    """Drop and recreate the typed, strict `patients` table. This is the
    real destination: the database now enforces correct types."""
    with conn.cursor() as cur:
        cur.execute("DROP TABLE IF EXISTS patients;")
        cur.execute("""
            CREATE TABLE patients (
                legacy_id   INTEGER PRIMARY KEY,
                lastname    VARCHAR(25),
                firstname   VARCHAR(25),
                dept        VARCHAR(25),
                visitdate   DATE,
                balance     NUMERIC(10,2),
                active      BOOLEAN,
                notes       TEXT,
                was_deleted BOOLEAN
            );
        """)
    conn.commit()
    print("patients table rebuilt")


# ---- small, explicit converters: text -> real type -----------------------
# Each returns the converted value, or raises so the row gets quarantined.

def to_int(text):
    if text is None or text.strip() == "":
        raise ValueError("empty integer")
    return int(text)

def to_date(text):
    # staging stores dates as "YYYY-MM-DD" or None
    if text is None or text.strip() == "":
        return None                      # empty date is allowed (NULL)
    return datetime.strptime(text, "%Y-%m-%d").date()

def to_numeric(text):
    if text is None or text.strip() == "":
        return None
    return float(text)

def to_bool(text):
    # NOTE: never use bool("False") -- that is True! Compare explicitly.
    if text is None:
        return None
    t = text.strip().lower()
    if t in ("true", "t", "1", "yes", "y"):
        return True
    if t in ("false", "f", "0", "no", "n"):
        return False
    raise ValueError(f"not a boolean: {text!r}")


def transform(conn):
    """Read every staging row, convert each text value to its real type,
    and insert into patients. Bad rows are skipped and reported instead of
    crashing the whole job. Deleted rows are KEPT (with the flag)."""
    read = conn.cursor()
    write = conn.cursor()

    read.execute("""
        SELECT legacy_id, lastname, firstname, dept, visitdate,
               balance, active, notes, was_deleted
        FROM staging_patients
    """)

    inserted = 0
    skipped = []

    for r in read.fetchall():
        (legacy_id, lastname, firstname, dept, visitdate,
         balance, active, notes, was_deleted) = r
        try:
            clean = (
                to_int(legacy_id),
                lastname, firstname, dept,
                to_date(visitdate),
                to_numeric(balance),
                to_bool(active),
                notes,
                was_deleted,
            )
        except Exception as e:
            skipped.append((legacy_id, str(e)))
            continue

        write.execute("""
            INSERT INTO patients
            (legacy_id, lastname, firstname, dept, visitdate,
             balance, active, notes, was_deleted)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, clean)
        inserted += 1

    conn.commit()
    read.close()
    write.close()

    print(f"transformed {inserted} rows into patients")
    if skipped:
        print(f"SKIPPED {len(skipped)} bad rows:")
        for legacy_id, reason in skipped:
            print(f"   legacy_id={legacy_id}: {reason}")


def profile(conn):
    with conn.cursor() as cur:
        print("\n--- PROFILE (patients) ---")
        cur.execute("SELECT count(*) FROM patients;")
        print("total rows:", cur.fetchone()[0])

        cur.execute("SELECT count(*) FROM patients WHERE was_deleted;")
        print("kept deleted rows:", cur.fetchone()[0])

        cur.execute("SELECT count(*) FROM patients WHERE visitdate IS NULL;")
        print("rows with NULL visit date:", cur.fetchone()[0])

        cur.execute("SELECT firstname, lastname, balance FROM patients ORDER BY legacy_id;")
        print("rows:")
        for fn, ln, bal in cur.fetchall():
            print(f"    {fn:10} {ln:10} {bal}")


if __name__ == "__main__":
    conn = connect()
    build_staging(conn)
    load(conn)
    build_clean(conn)
    transform(conn)
    profile(conn)
    conn.close()
    print("\nDone. staging_patients = workbench, patients = clean.")