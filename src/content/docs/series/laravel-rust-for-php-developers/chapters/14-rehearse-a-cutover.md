---
title: "14 · Rehearse a PHP-to-Rust cutover"
description: "Build Harbour CRM in release mode, check the contact feed against a PHP fixture and practise switching back."
series: "laravel-rust-for-php-developers"
---

## Introduction

In [Chapter 1](/series/laravel-rust-for-php-developers/chapters/01-why-laravel-rust/), you caught a contact from South in North’s feed. Now imagine the Harbour team is ready to move that one read-only endpoint to Rust. Before switching it, you want to know two things. Will North still get the same response? Can you switch back if the new response changes unexpectedly?

You’ll run the CRM you built in release mode. Then you’ll check an actual Rust response against a PHP fixture, switch the rehearsal to Rust, and make a small change that forces you to switch back.

## What you’ll build

Start in the app you built through [Chapter 13](/series/laravel-rust-for-php-developers/chapters/13-queued-exports/). You’ll use three terminals for the web server, the queue worker and the comparison commands. The fictional North and South contacts go into a fresh SQLite database.

The PHP side of the rehearsal is a saved response for North. The Rust side is the JSON you capture from the signed-in release app. A local text file selects which saved response your rehearsal serves. In the rollout you’re modelling, PHP still handles writes and sessions. You can practise the decision in your own app with Python 3 and `sqlite3`.

## From Laravel PHP

The checks will feel familiar if you’ve shipped a Laravel PHP app. Apply migrations, build the frontend and check the app and worker. Here, Cargo builds the Rust code and migrations into a release binary. Run it from the project root so it can read its assets and views. Start the worker with that same binary so it runs the matching job code. [Laravel Rust deployment guide, v0.3.0](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/deployment.md)

The data check has two parts. Chapter 13’s **download** is a file of contacts. Compare who’s in the file by email and name. Chapter 12’s **feed** has an HTTP contract too. North must get the right contacts, in order, with the fields and pagination the caller expects. An export can match while the HTTP feed still breaks a client.

## Build it

### 1. Prepare a clean release rehearsal

Stop any development server or Vite process for this app. From the project root in terminal A, use a fresh database filename. If you repeat the exercise, pick a new name in both terminal blocks below. The app uses the local key in your Chapter 2 `.env`.

```bash
export APP_ENV=local
export APP_URL=http://127.0.0.1:8000
export DATABASE_URL='sqlite://storage/app/cutover-rehearsal.sqlite?mode=rwc'
export QUEUE_CONNECTION=database
mkdir -p storage/app
npm run build
cargo build --release --locked
./target/release/laravel-rust-crm migrate
./target/release/laravel-rust-crm db:seed
```

The seeder creates the workspace called **Harbour Demo**. Treat that workspace as North for the rehearsal. Add a separate South workspace with one contact. You’ll add North’s contacts through the app after you sign in.

```bash
sqlite3 -bail storage/app/cutover-rehearsal.sqlite <<'SQL'
PRAGMA foreign_keys = ON;
BEGIN;
INSERT INTO workspaces (name, created_at, updated_at)
VALUES ('South', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP);
INSERT INTO contacts (workspace_id, name, email, created_at, updated_at)
VALUES ((SELECT id FROM workspaces WHERE name = 'South'),
        'Sam Ortiz', 'sam@example.test', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP);
COMMIT;
SQL
```

Start the release web process in terminal A and leave it running.

```bash
./target/release/laravel-rust-crm serve --host 127.0.0.1 --port 8000
```

### 2. Create the PHP baseline

In terminal C, from the CRM root, make the directory for your rehearsal files.

```bash
mkdir -p exercises/cutover
```

Create `exercises/cutover/php-contacts.csv`. This is the PHP team’s sample export.

```csv
name,email
Ada Nguyen,ADA@example.test
Zoe Shaw,zoe@example.test
```

Create `exercises/cutover/php-feed.json`. This is the response the North client expects. The two example PHP IDs belong to its own database.

```json
{
  "current_page": 1,
  "per_page": 20,
  "last_page": 1,
  "total": 2,
  "next_page_url": null,
  "data": [
    {"id": 42, "name": "Ada Nguyen", "email": "ada@example.test", "company_id": null},
    {"id": 20, "name": "Zoe Shaw", "email": "zoe@example.test", "company_id": null}
  ]
}
```

### 3. Write the two checks

Create `exercises/cutover/reconcile.py`. It trims names and compares them by normalised email. A row can move within the file and still describe the same person. A missing, extra or changed contact returns exit status 1.

```python
"""Compare the synthetic PHP contacts CSV with a Harbour CRM JSON export."""

import argparse
import csv
import json
from pathlib import Path


def index(rows):
    contacts = {}
    for row in rows:
        email = row["email"].strip().lower()
        name = row["name"].strip()
        if not email or not name:
            raise ValueError("Each row needs an email and a name")
        if email in contacts:
            raise ValueError(f"Duplicate email in fixture: {email}")
        contacts[email] = name
    return contacts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("php_csv", type=Path)
    parser.add_argument("rust_json", type=Path)
    args = parser.parse_args()

    try:
        with args.php_csv.open(encoding="utf-8", newline="") as source:
            php = index(csv.DictReader(source))
        with args.rust_json.open(encoding="utf-8") as target:
            rows = json.load(target)
        if not isinstance(rows, list):
            raise ValueError("The Rust export must contain an array")
        rust = index(rows)
    except (KeyError, TypeError, AttributeError, ValueError, OSError) as error:
        parser.exit(2, f"Invalid fixture: {error}\n")

    missing = sorted(php.keys() - rust.keys())
    extra = sorted(rust.keys() - php.keys())
    changed = sorted(key for key in php.keys() & rust.keys() if php[key] != rust[key])

    for label, keys in [("Missing", missing), ("Extra", extra), ("Changed", changed)]:
        for key in keys:
            print(f"{label}: {key}")

    if missing or extra or changed:
        return 1

    print(f"Matched {len(php)} contact(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

Create `exercises/cutover/feed.py`. It checks the four fields on each row, the order of the rows and the pagination values. It validates that each row has a unique positive ID within the page. PHP and Rust still get to assign their own IDs in this exercise. If your real client uses those IDs to open records elsewhere, define how the IDs map before moving the endpoint.

```python
"""Check a saved page of the contact feed and select the response for the rehearsal."""

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROW_FIELDS = {"id", "name", "email", "company_id"}
PAGE_FIELDS = ("current_page", "per_page", "last_page", "total", "next_page_url")


def read_feed(source):
    return json.loads((HERE / f"{source}-feed.json").read_text(encoding="utf-8"))


def contact_rows(feed):
    rows = feed["data"]
    if not isinstance(rows, list):
        raise ValueError("data must be an array")
    identities = set()
    contacts = []
    for row in rows:
        if not isinstance(row, dict) or set(row) != ROW_FIELDS:
            raise ValueError("Each row needs exactly id, name, email and company_id")
        identity = row["id"]
        if type(identity) is not int or identity <= 0 or identity in identities:
            raise ValueError("Contact IDs must be positive and unique on this page")
        identities.add(identity)
        contacts.append((row["name"], row["email"], row["company_id"]))
    return contacts


def check():
    expected = read_feed("php")
    actual = read_feed("rust")
    try:
        if contact_rows(actual) != contact_rows(expected):
            print("Mismatch: North contacts or their order differ.")
            return 1
    except ValueError as error:
        print(f"Mismatch: {error}")
        return 1

    for field in PAGE_FIELDS:
        value = actual[field]
        if type(value) is not type(expected[field]) or value != expected[field]:
            print(f"Mismatch: {field} expected {expected[field]!r}, got {value!r}.")
            return 1
    print("Feed matches PHP for North.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["check", "show"])
    args = parser.parse_args()
    try:
        if args.action == "check":
            return check()
        source = (HERE / "active-source").read_text(encoding="utf-8").strip()
        if source not in ("php", "rust"):
            raise ValueError("active-source must contain php or rust")
        response = (HERE / f"{source}-feed.json").read_text(encoding="utf-8")
        print(f"Serving {source.upper()} in this rehearsal.", file=sys.stderr)
        print(response, end="")
        return 0
    except (KeyError, OSError, TypeError, ValueError) as error:
        parser.exit(2, f"Cannot read rehearsal data: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
```

## Verify it

### Check the release and worker

In terminal C, check the release server. Expect HTTP `200`.

```bash
curl --fail --silent --output /dev/null --write-out '%{http_code}\n' http://127.0.0.1:8000/up
```

Open [Contacts](http://127.0.0.1:8000/crm/contacts) and sign in as `editor@example.test` with password `harbour-local-demo`. Add **Zoe Shaw** (`zoe@example.test`) first and **Ada Nguyen** (`ada@example.test`) second. Leave their companies blank. Inserting them in that order lets you check that the feed sorts by name. Click **Queue contact export**.

In terminal B, from the app root, run the release worker on the same database.

```bash
export APP_ENV=local
export APP_URL=http://127.0.0.1:8000
export DATABASE_URL='sqlite://storage/app/cutover-rehearsal.sqlite?mode=rwc'
export QUEUE_CONNECTION=database
./target/release/laravel-rust-crm queue:work --stop-when-empty
```

Refresh Contacts, click **Download contact export**, and put the downloaded file in `exercises/cutover/contacts.json`. Run the check in terminal C. Expect `Matched 2 contact(s).`.

```bash
python3 exercises/cutover/reconcile.py exercises/cutover/php-contacts.csv exercises/cutover/contacts.json
```

### Capture the live feed

While still signed in, use **Contact feed (JSON)** on Contacts to look at the response. Check that Ada appears before Zoe and that Sam is absent. Then return to Contacts. Open the browser’s Developer Tools **Console** and run the snippet below. It makes an ordinary same-origin GET with your existing session and downloads its response as JSON. Put that file in `exercises/cutover/rust-feed.json`.

```js
(async () => {
  const response = await fetch("/crm/contacts.json", {
    headers: { Accept: "application/json" },
  });
  if (response.status !== 200) {
    throw new Error(`Expected HTTP 200, got ${response.status}`);
  }
  const feed = await response.json();
  const file = new Blob([JSON.stringify(feed, null, 2) + "\n"], {
    type: "application/json",
  });
  const url = URL.createObjectURL(file);
  const link = document.createElement("a");
  link.href = url;
  link.download = "rust-feed.json";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
})();
```

Check the captured response in terminal C. Expect `Feed matches PHP for North.`.

```bash
python3 exercises/cutover/feed.py check
```

## Try it

### Switch to Rust, then switch back

Your rule for this rehearsal is simple. If the Rust feed fails the comparison, return the read path to PHP. Imagine someone saw unexpected contacts shortly after you switched. Can you return the original response without touching the database?

1. Select the PHP fixture and save exactly what the rehearsal serves. Expect `Serving PHP in this rehearsal.`.

   ```bash
   printf '%s\n' php > exercises/cutover/active-source
   python3 exercises/cutover/feed.py show > exercises/cutover/php-before.json
   ```

2. Check Rust before switching. If the comparison passes, select Rust and show its response. Expect `Serving RUST in this rehearsal.` and two contacts, Ada then Zoe.

   ```bash
   python3 exercises/cutover/feed.py check &&
     printf '%s\n' rust > exercises/cutover/active-source &&
     python3 exercises/cutover/feed.py show
   ```

3. In the release app, add **Rae Patel** (`rae@example.test`) in North. This simulates a row present on the Rust side but missing from the PHP baseline. Run the capture snippet again. Replace `exercises/cutover/rust-feed.json` with the **new** download, even if your browser added a number to the downloaded filename. Run the check and print its exit status. Expect the North contacts mismatch and status `1`.

   ```bash
   python3 exercises/cutover/feed.py check
   printf 'Check exit status: %s\n' "$?"
   ```

4. Return to PHP. Save the response again and compare it with what you saved before the switch.

   ```bash
   printf '%s\n' php > exercises/cutover/active-source
   python3 exercises/cutover/feed.py show > exercises/cutover/php-after.json
   cmp -s exercises/cutover/php-before.json exercises/cutover/php-after.json &&
     printf '%s\n' 'PHP response restored byte for byte.'
   ```

<details>
<summary>Check your answer</summary>

The first check passed with Ada and Zoe. The second failed because the Rust response now included Rae. Switching the selection back served the original PHP response byte for byte, while Rae’s row was still in the Rust database. You rolled back a read decision. In the rollout this models, PHP writes and sessions continue throughout, and any schema both apps need stays available through the rollback window.

</details>

## Checkpoint

You started this course by spotting one extra name. You’ve now run a release that serves the feed, tested the response as a caller would, and rehearsed falling back when the data diverged.

[Browse the completed rehearsal on GitHub](https://github.com/dalehurley/laravel-rust-crm/tree/v0.3.0-chapter-14) · [Compare with Chapter 13](https://github.com/dalehurley/laravel-rust-crm/compare/v0.3.0-chapter-13...v0.3.0-chapter-14)

[Return to the course overview](/series/laravel-rust-for-php-developers/)
