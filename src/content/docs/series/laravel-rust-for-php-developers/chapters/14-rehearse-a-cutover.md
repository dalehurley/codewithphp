---
title: "14 · Rehearse a PHP-to-Rust cutover"
description: "Build Harbour CRM in release mode, check the contact feed against a PHP fixture and practise switching back."
series: "laravel-rust-for-php-developers"
---

## Introduction

Chapter 1’s Rust response sent Sam to the wrong team. Now the real Rust feed is ready for rehearsal. Can North get the same response as it does in PHP, and can you restore the original if the two sides diverge? [Chapter 1 · Why Laravel Rust?](/series/laravel-rust-for-php-developers/chapters/01-why-laravel-rust/)

Use the compiled app to test the feed, then switch and roll back one read path in a local rehearsal.

## What you’ll build

Start in your Chapter 13 app. Set aside three terminals for the server, the worker and the comparison commands. Use a fresh SQLite database, plus Python 3 and `sqlite3`. [Chapter 13 · Queue a contacts export](/series/laravel-rust-for-php-developers/chapters/13-queued-exports/)

A saved PHP response represents the current read path. Capture the Rust response from the signed-in release app. A local file selects which response to show as you practise the switch. In the rollout this models, PHP still owns writes and sessions.

## From Laravel PHP

A Laravel PHP release needs migrations, frontend assets and working web and queue processes. Run the same checks here. Cargo compiles the app and its migrations into a release binary, which still reads assets and views from the project root. Run the worker with the same binary. [Laravel Rust deployment guide, v0.3.0](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/deployment.md)

Check the export by matching emails and names. For the feed, check the fields, row order, pagination and workspace the caller expects. Two exports can agree while their paginated feeds differ.

## Build it

### 1. Prepare a clean release rehearsal

Stop Chapter 13’s server and any Vite process for this app. In terminal A at the project root, point the release at a fresh database. If you repeat the lab, update the filename in both terminal blocks. Keep the app key from Chapter 2.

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

The check in terminal C should print `Feed matches PHP for North.`

```bash
python3 exercises/cutover/feed.py check
```

## Try it

### Switch to Rust, then switch back

Switch only after the Rust feed matches the PHP fixture. If the check fails after switching, return the read path to PHP and verify the restored response.

1. Select the PHP fixture and save the response. The command prints `Serving PHP in this rehearsal.`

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

The two-contact response passed. Adding Rae changed Rust’s response and made the check fail. Switching back restored the PHP fixture byte for byte while Rae’s row stayed in Rust. For a real pilot, keep both apps’ required schema available through the rollback window.

</details>

## Checkpoint

In Chapter 1 you spotted a contact in the wrong response. You can now build the scoped route, test its contract, run it in a release and explain when to switch back.

[Browse the completed rehearsal on GitHub](https://github.com/dalehurley/laravel-rust-crm/tree/v0.3.0-chapter-14) · [Compare with Chapter 13](https://github.com/dalehurley/laravel-rust-crm/compare/v0.3.0-chapter-13...v0.3.0-chapter-14)

### Build one more read path

In a branch of your own app, add `GET /crm/deals/open.json`. Start with the contact feed in Chapter 12 and the `DealStage` rules from Chapters 3 and 10. Decide which fields to expose, then scope by workspace and open stage before paginating.

Write a feature test that proves a North viewer sees North’s Prospect and Qualified deals. Include a North deal in Won, a North deal in Lost and a South deal in Prospect. Check the exact returned IDs and the total. Add a guest JSON request that returns 401.

Once it passes, pick a read-only route in a Laravel PHP app you know. Write down who can call it, which rows it may return and what you’d check before switching callers. Define that contract first, then build the Rust handler, verify the response and rehearse the fallback.

[Return to the course overview](/series/laravel-rust-for-php-developers/)
