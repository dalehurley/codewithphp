"""Run the release, replay the cutover and compare the old and new checks."""

import argparse
import base64
import json
import re
import runpy
import secrets
import socket
import sqlite3
import subprocess
import tempfile
import time
from pathlib import Path
from urllib.request import urlopen


HERE = Path(__file__).resolve().parent
chapter13 = runpy.run_path(str(HERE / "verify-chapter-13.py"))
ROOT, CHAPTERS = chapter13["ROOT"], chapter13["CHAPTERS"]
run, section, blocks = (chapter13[name] for name in ("run", "section", "blocks"))
LESSON = CHAPTERS / "14-rehearse-a-cutover.md"
BASELINE = "2856c0a927f5b3604b1561e52aa5f28ca24db78a"
LAB = Path("exercises/cutover")


def lab_files(lesson):
    build = section(lesson, "Build it")
    csv_fixture, = blocks(build, "csv")
    json_fixture, = blocks(build, "json")
    reconcile, feed = blocks(build, "python")
    return {
        "php-contacts.csv": csv_fixture,
        "php-feed.json": json_fixture,
        "reconcile.py": reconcile,
        "feed.py": feed,
    }


BROWSER = r"""
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { copyFile, readFile } from "node:fs/promises";
import { join } from "node:path";
import { chromium } from "playwright";
const configuration = JSON.parse(process.argv[1]);
const { app, base, worker, reconcile, check, capture, exercise } = configuration;
const lab = join(app, "exercises", "cutover");

const shell = (command) => {
    const result = spawnSync("bash", ["-c", command], {cwd: app, encoding: "utf8", timeout: 120000});
    assert.ifError(result.error);
    assert.equal(result.status, 0, result.stdout + result.stderr);
    return result;
};

const browser = await chromium.launch({channel: "chrome"});
try {
    const page = await browser.newPage();
    const guest = await page.request.get(base + "/crm/contacts.json", {headers: {Accept: "application/json"}});
    assert.equal(guest.status(), 401);
    await page.goto(base + "/crm/contacts");
    await page.waitForURL(base + "/login");
    await page.getByLabel("Email").fill("editor@example.test");
    await page.getByLabel("Password").fill("harbour-local-demo");
    await page.getByRole("button", {name: "Sign in"}).click();
    await page.waitForURL(base + "/crm/contacts");

    async function post(path, button) {
        const sent = page.waitForResponse(res => res.url() === base + path && res.request().method() === "POST");
        await page.getByRole("button", {name: button, exact: true}).click();
        const response = await sent;
        assert.ok([302, 303].includes(response.status()));
        assert.equal(new URL(response.headers().location, base).pathname, "/crm/contacts");
    }

    async function add(name, email) {
        const form = page.locator("form").filter({has: page.getByRole("button", {name: "Add contact", exact: true})});
        await form.getByLabel("Name", {exact: true}).fill(name);
        await form.getByLabel("Email", {exact: true}).fill(email);
        await post("/crm/contacts", "Add contact");
        await page.locator(`input[name="email"][value="${email}"]`).waitFor();
    }

    await add("Zoe Shaw", "zoe@example.test");
    await add("Ada Nguyen", "ada@example.test");
    await post("/crm/contact-export", "Queue contact export");
    assert.equal((await page.request.get(base + "/crm/contact-export")).status(), 404);
    shell(worker);
    await page.reload();
    const exportEvent = page.waitForEvent("download");
    await page.getByRole("link", {name: /^Download contact export/}).click();
    const exported = await exportEvent;
    assert.equal(exported.suggestedFilename(), "contacts.json");
    await exported.saveAs(join(lab, "contacts.json"));
    assert.match(shell(reconcile).stdout, /Matched 2 contact\(s\)\./);
    const snapshot = JSON.parse(await readFile(join(lab, "contacts.json"), "utf8"));
    assert.deepEqual(snapshot.map(row => row.name), ["Zoe Shaw", "Ada Nguyen"]);

    const feedResponse = page.waitForResponse(response => response.url() === base + "/crm/contacts.json");
    await page.getByRole("link", {name: "Contact feed (JSON)"}).click();
    await page.waitForURL(base + "/crm/contacts.json");
    const feed = await feedResponse;
    assert.equal(feed.status(), 200);
    assert.deepEqual((await feed.json()).data.map(row => row.name), ["Ada Nguyen", "Zoe Shaw"]);
    await page.goBack();
    await page.waitForURL(base + "/crm/contacts");

    async function saveLiveFeed() {
        const downloadEvent = page.waitForEvent("download");
        await page.evaluate(capture);
        const downloaded = await downloadEvent;
        assert.equal(downloaded.suggestedFilename(), "rust-feed.json");
        await downloaded.saveAs(join(lab, "rust-feed.json"));
    }

    await saveLiveFeed();
    await copyFile(join(lab, "rust-feed.json"), join(lab, "verified-rust-feed.json"));
    assert.match(shell(check).stdout, /Feed matches PHP for North\./);
    const before = shell(exercise[0]);
    assert.match(before.stderr, /Serving PHP in this rehearsal/);
    const switched = shell(exercise[1]);
    assert.match(switched.stdout, /Feed matches PHP for North\.\n/);
    assert.match(switched.stderr, /Serving RUST in this rehearsal/);
    const rustBody = JSON.parse(switched.stdout.slice(switched.stdout.indexOf("{")));
    assert.deepEqual(rustBody.data.map(row => row.name), ["Ada Nguyen", "Zoe Shaw"]);

    await add("Rae Patel", "rae@example.test");
    await saveLiveFeed();
    const mismatch = shell(exercise[2]);
    assert.match(mismatch.stdout, /Mismatch: North contacts or their order differ\./);
    assert.match(mismatch.stdout, /Check exit status: 1/);
    const after = shell(exercise[3]);
    assert.match(after.stderr, /Serving PHP in this rehearsal/);
    assert.match(after.stdout, /PHP response restored byte for byte/);

    const original = await readFile(join(lab, "php-before.json"));
    assert.deepEqual(original, await readFile(join(lab, "php-after.json")));
    assert.deepEqual(original, await readFile(join(lab, "php-feed.json")));
    const live = await page.request.get(base + "/crm/contacts.json");
    assert.equal(live.status(), 200);
    assert.deepEqual((await live.json()).data.map(row => row.name), ["Ada Nguyen", "Rae Patel", "Zoe Shaw"]);
    console.log("Release browser: guest JSON 401, worker matched 2, feed ordered Ada then Zoe.");
    console.log("Switch: PHP → Rust → mismatch (exit 1) → PHP, byte-identical response restored and Rae still in Rust.");
} finally {
    await browser.close();
}
"""


def check_release(app, lesson):
    build = section(lesson, "Build it")
    setup, seed, serve, mkdir = blocks(build, "bash")
    verify = section(lesson, "Verify it")
    health, worker, reconcile, check = blocks(verify, "bash")
    capture, = blocks(verify, "js")
    exercise = blocks(section(lesson, "Try it"), "bash", indent="   ")
    assert len(exercise) == 4
    assert (app / "node_modules").exists(), "Install the Chapter 13 app's frontend dependencies"
    database = app / "storage/app/cutover-rehearsal.sqlite"
    assert not database.exists(), "Use a fresh copy of the Chapter 13 app"
    env = app / ".env"
    if not env.exists():
        key = base64.b64encode(secrets.token_bytes(32)).decode()
        env.write_text(f"APP_KEY=base64:{key}\n")
    with socket.socket() as address:
        address.bind(("127.0.0.1", 0))
        port = address.getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    setup = setup.replace("http://127.0.0.1:8000", base)
    worker = worker.replace("http://127.0.0.1:8000", base)
    health = health.replace("http://127.0.0.1:8000", base)
    serve = serve.replace("--port 8000", f"--port {port}")
    run(["bash", "-ec", setup + seed + mkdir], app)
    for path, contents in lab_files(lesson).items():
        (app / LAB / path).write_text(contents)
    with sqlite3.connect(database) as db:
        contacts = db.execute(
            "SELECT workspaces.name, contacts.name FROM contacts JOIN workspaces ON workspace_id = workspaces.id"
        ).fetchall()
    assert contacts == [("South", "Sam Ortiz")], contacts

    config = json.dumps({
        "app": str(app), "base": base, "worker": worker, "reconcile": reconcile,
        "check": check, "capture": capture, "exercise": exercise,
    })
    exports = "\n".join(setup.splitlines()[:4]) + "\n"
    with tempfile.TemporaryFile(mode="w+") as log:
        server = subprocess.Popen(["bash", "-ec", exports + "exec " + serve], cwd=app, stdout=log, stderr=log)
        try:
            for _ in range(80):
                if server.poll() is not None:
                    break
                try:
                    with urlopen(base + "/up", timeout=0.5) as response:
                        assert response.status == 200
                    break
                except OSError:
                    time.sleep(0.25)
            else:
                raise RuntimeError("Release server did not start")
            if server.poll() is not None:
                log.seek(0)
                raise RuntimeError(log.read())
            assert run(["bash", "-ec", health], app).strip() == "200"
            print("Release binary /up: 200")
            print(run(["node", "--input-type=module", "-e", BROWSER, config], ROOT).strip())
        finally:
            if server.poll() is None:
                server.terminate()
            server.wait(timeout=25)


def compare(app, reference, lesson):
    fixtures = lab_files(lesson)
    original = run(
        ["git", "show", "chapter-14:exercises/cutover/reconcile.py"], reference
    )
    download = json.loads((app / LAB / "contacts.json").read_text())
    feed = json.loads((app / LAB / "verified-rust-feed.json").read_text())
    ada, zoe = feed["data"]
    changed_name = "Ada Changed"
    changed_download = [
        {**row, "name": changed_name} if row["email"] == ada["email"] else row for row in download
    ]
    south = {"id": 99, "name": "Sam Ortiz", "email": "sam@example.test", "company_id": None}
    without_company = {field: value for field, value in ada.items() if field != "company_id"}
    cases = [
        ("changed name in the export and feed",
         {**feed, "data": [{**ada, "name": changed_name}, zoe]}, changed_download, True),
        ("a contact missing from the feed", {**feed, "data": [ada]}, download, False),
        ("South present in North's feed", {**feed, "data": [ada, zoe, south]}, download, False),
        ("feed order reversed", {**feed, "data": [zoe, ada]}, download, False),
        ("incorrect feed total", {**feed, "total": feed["total"] + 1}, download, False),
        ("feed row missing company_id", {**feed, "data": [without_company, zoe]}, download, False),
    ]

    with tempfile.TemporaryDirectory(prefix="cutover-checks-") as tmp:
        scratch = Path(tmp)
        for name, contents in fixtures.items():
            (scratch / name).write_text(contents)
        (scratch / "original.py").write_text(original)
        baseline = ["python3", "original.py", "php-contacts.csv", "contacts.json"]
        revised = ["python3", "reconcile.py", "php-contacts.csv", "contacts.json"]
        compare_feed = ["python3", "feed.py", "check"]
        (scratch / "contacts.json").write_text(json.dumps(download))
        (scratch / "rust-feed.json").write_text(json.dumps(feed))
        assert "Matched 2" in run(baseline, scratch)
        assert "Matched 2" in run(revised, scratch)
        assert "Feed matches PHP" in run(compare_feed, scratch)

        for label, candidate, exported, caught_before in cases:
            (scratch / "contacts.json").write_text(json.dumps(exported))
            (scratch / "rust-feed.json").write_text(json.dumps(candidate))
            status = 1 if caught_before else 0
            expected = "Changed:" if caught_before else "Matched 2"
            assert expected in run(baseline, scratch, status=status)
            assert expected in run(revised, scratch, status=status)
            assert "Mismatch:" in run(compare_feed, scratch, status=1)
            print(f"{label}: original {'caught' if caught_before else 'missed'}, revised caught")
        print("Seeded cutover faults detected: 1/6 → 6/6")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--app", type=Path, required=True, help="Disposable Chapter 13 app with frontend dependencies")
    cli.add_argument("--reference", type=Path, required=True, help="CRM checkout with the original chapter-14 tag")
    args = cli.parse_args()
    lesson = (ROOT / LESSON).read_text()
    old = run(["git", "show", f"{BASELINE}:{LESSON}"], ROOT)
    counts = [len(re.findall(r"^[ \t]*```(?:csv|json|python|js)$", text, flags=re.M)) for text in (old, lesson)]
    assert counts == [0, 5], counts
    print(f"Fixture, comparison and capture blocks: {counts[0]} → {counts[1]}")
    app = args.app.resolve()
    check_release(app, lesson)
    compare(app, args.reference.resolve(), lesson)


if __name__ == "__main__":
    main()
