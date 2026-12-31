"""Local handoff journal. One directory per project."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sqlite3
from datetime import datetime, timezone


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def latest(db):
    last = None
    for number, row in enumerate(db.execute(
            "SELECT rev, utc, body, hash FROM entries ORDER BY rev"), 1):
        rev, utc, body, checksum = row
        if rev != number or digest(body) != checksum:
            raise ValueError(f"Damaged revision {number}")
        last = dict(rev=rev, utc=utc, body=body, sha256=checksum)
    return last


def save(db, expected, body):
    if not body.strip():
        raise ValueError("Empty checkpoint")
    with db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS entries("
                   "rev INTEGER PRIMARY KEY, utc TEXT, body TEXT, hash TEXT)")
        old = latest(db)
        current = old["rev"] if old else 0
        if old and old["body"] == body and expected in (current, current - 1):
            return current
        if expected != current:
            raise ValueError(f"Conflict: current revision is {current}. Run show.")
        db.execute("INSERT INTO entries VALUES(?,?,?,?)",
                   (current + 1, datetime.now(timezone.utc).isoformat(),
                    body, digest(body)))
        return current + 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("save")
    add.add_argument("expected", type=int)
    add.add_argument("file", type=Path)
    commands.add_parser("show")
    args = parser.parse_args()
    os.umask(0o077)
    try:
        if args.command == "save":
            body = args.file.read_text(encoding="utf-8")
            db = sqlite3.connect(".relay.sqlite")
            print(save(db, args.expected, body))
        else:
            db = sqlite3.connect("file:.relay.sqlite?mode=ro", uri=True)
            print(json.dumps(latest(db), ensure_ascii=False, indent=2))
    except (OSError, sqlite3.Error, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
