"""Replay Chapter 13, compare export tests and download a real worker's output."""

import argparse
import os
import re
import runpy
import tempfile
import textwrap
from pathlib import Path


HERE = Path(__file__).resolve().parent
chapter12 = runpy.run_path(str(HERE / "verify-chapter-12.py"))
chapter11, chapter10, chapter9, chapter8, chapter7, chapter6, chapter5 = (
    chapter12[name] for name in ("chapter11", "chapter10", "chapter9", "chapter8", "chapter7", "chapter6", "chapter5")
)
ROOT, CHAPTERS = chapter12["ROOT"], chapter12["CHAPTERS"]
run, section, blocks, append, replace_once = (
    chapter12[name] for name in ("run", "section", "blocks", "append", "replace_once")
)
LESSON = CHAPTERS / "13-queued-exports.md"
BASELINE = "77516fa98a360048a1d6157375affbb58892dc6b"
COMMAND = ["cargo", "test", "--locked", "--test", "contact_exports"]


def apply_build(app, lesson, reference):
    build = section(lesson, "Build it")
    migration, model, models, job, jobs, lib, handler, handlers, routes, query, props = blocks(build, "rust")
    prop_type, controls = blocks(build, "tsx")
    files = {
        "database/migrations/2026_12_02_060000_create_contact_exports.rs": migration,
        "src/models/contact_export.rs": model,
        "src/jobs/export_contacts.rs": job,
        "src/jobs/mod.rs": jobs,
        "src/http/handlers/contact_exports.rs": handler,
    }
    for relative, code in files.items():
        path = app / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(code)
    append(app / "src/models/mod.rs", models)
    lib_path = app / "src/lib.rs"
    lib_path.write_text(lib_path.read_text() + lib)
    handler_modules = app / "src/http/handlers/mod.rs"
    handler_modules.write_text(replace_once(handler_modules.read_text(), "pub mod contact_feed;", handlers + "pub mod contact_feed;"))
    web = app / "src/routes/web.rs"
    source = replace_once(web.read_text(), "companies, contact_feed,", "companies, contact_exports, contact_feed,")
    feed_route = '        route.get("/crm/contacts.json", contact_feed::index);\n'
    web.write_text(replace_once(source, feed_route, feed_route + textwrap.indent(routes, "        ")))
    contacts = app / "src/http/handlers/contacts.rs"
    source = replace_once(contacts.read_text(), "{Company, Contact, User}", "{Company, Contact, ContactExport, User}")
    workspace = "    let workspace = user.require_workspace()?;\n    let companies"
    source = replace_once(source, workspace, workspace.replace("    let companies", textwrap.indent(query, "    ") + "    let companies"))
    contacts.write_text(replace_once(source, "props! { contacts, companies, can_edit => user.can_edit }", props.strip()))
    page = app / "resources/js/pages/Crm/Contacts.tsx"
    source = replace_once(page.read_text(), "    companies,\n    can_edit,", "    companies,\n    export_generated_at,\n    can_edit,")
    source = replace_once(source, "    companies: Company[];\n    can_edit:", "    companies: Company[];\n" + textwrap.indent(prop_type, "    ") + "    can_edit:")
    anchor = '                Contact feed (JSON)\n            </a>\n'
    page.write_text(replace_once(source, anchor, anchor + textwrap.indent(controls, "            ")))

    for relative in (*files, handler_modules.relative_to(app), contacts.relative_to(app), web.relative_to(app),
                     page.relative_to(app), "src/models/mod.rs", "src/lib.rs"):
        expected = run(["git", "show", f"v0.3.0-chapter-13:{relative}"], reference)
        assert (app / relative).read_text() == expected, relative


def check_tests(app, lesson):
    verify = section(lesson, "Verify it")
    test, = blocks(verify, "rust")
    assert blocks(verify, "bash")[0].split() == COMMAND
    (app / "tests/contact_exports.rs").write_text(test)
    assert "3 passed" in run(COMMAND, app)


def compare(app, reference):
    old = app / "tests/contact_exports_baseline.rs"
    old.write_text(run(["git", "show", "chapter-13:tests/contact_exports.rs"], reference))
    baseline = COMMAND[:-1] + [old.stem]
    assert "2 passed" in run(baseline, app)
    job = app / "src/jobs/export_contacts.rs"
    handler = app / "src/http/handlers/contact_exports.rs"
    trials = [
        ("worker includes a second workspace", job,
         "            .filter(Contact::workspace_id.eq(self.workspace_id))\n", "", True),
        ("regeneration keeps stale contents", job,
         "(ContactExport::contents, ContactExport::generated_at)",
         "(ContactExport::workspace_id, ContactExport::generated_at)", False),
        ("download omits no-store", handler, '"private, no-store"', '"private"', False),
        ("500 contacts are rejected", job, "if contacts.len() > 500", "if contacts.len() >= 500", False),
        ("501 contacts are silently truncated", job, ".limit(501)", ".limit(500)", False),
    ]
    for label, path, before, after, caught_before in trials:
        source = path.read_text()
        path.write_text(replace_once(source, before, after))
        try:
            for command, total, catches in ((baseline, 2, caught_before), (COMMAND, 3, True)):
                result = run(command, app, status=101 if catches else 0)
                assert f"running {total} test" in result, result
                assert ("test result: FAILED" if catches else f"{total} passed") in result, result
        finally:
            path.write_text(source)
        print(f"{label}: original {'caught' if caught_before else 'missed'}, revised caught")
    old.unlink()
    print("Seeded export faults detected: 1/5 → 5/5")


BROWSER = """
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { readFile } from "node:fs/promises";
import { chromium } from "playwright";
const [, base, app, database, ...worker] = process.argv;
const queued = () => execFileSync(
    "sqlite3", [database, "select count(*) from jobs"], {cwd: app, encoding: "utf8"}
).trim();
const browser = await chromium.launch({channel: "chrome"});
try {
    const page = await browser.newPage();
    await page.goto(base + "/crm/contacts");
    await page.waitForURL(base + "/login");
    await page.getByLabel("Email").fill("editor@example.test");
    await page.getByLabel("Password").fill("harbour-local-demo");
    await page.getByRole("button", {name: "Sign in"}).click();
    await page.waitForURL(base + "/crm/contacts");
    const post = async (path, button) => {
        const response = page.waitForResponse(res => res.url() === base + path && res.request().method() === "POST");
        await page.getByRole("button", {name: button, exact: true}).click();
        const result = await response;
        assert.ok([302, 303].includes(result.status()), `Unexpected POST status: ${result.status()}`);
        assert.equal(new URL(result.headers().location, base).pathname, "/crm/contacts");
    };
    const addContact = async (name, email) => {
        const form = page.locator("form").filter({has: page.getByRole("button", {name: "Add contact", exact: true})});
        await form.getByLabel("Name", {exact: true}).fill(name);
        await form.getByLabel("Email", {exact: true}).fill(email);
        await post("/crm/contacts", "Add contact");
        await page.locator(`input[name="email"][value="${email}"]`).waitFor();
    };
    await addContact("Ada", "ada@example.test");
    await post("/crm/contact-export", "Queue contact export");
    assert.equal(queued(), "1");
    await page.getByText(/No export generated yet/).waitFor();
    const waiting = await page.request.get(base + "/crm/contact-export");
    assert.equal(waiting.status(), 404);

    await addContact("Zoe", "zoe@example.test");
    assert.equal(queued(), "1");
    execFileSync(worker[0], worker.slice(1), {cwd: app, timeout: 120000});
    assert.equal(queued(), "0");

    await page.reload();
    const downloadEvent = page.waitForEvent("download");
    await page.getByRole("link", {name: /^Download contact export/}).click();
    const download = await downloadEvent;
    assert.equal(download.suggestedFilename(), "contacts.json");
    const rows = JSON.parse(await readFile(await download.path(), "utf8"));
    assert.deepEqual(rows, [
        {id: 1, name: "Ada", email: "ada@example.test", company_id: null},
        {id: 2, name: "Zoe", email: "zoe@example.test", company_id: null},
    ]);
    const complete = await page.request.get(base + "/crm/contact-export");
    assert.equal(complete.status(), 200);
    assert.equal(complete.headers()["cache-control"], "private, no-store");
    console.log("Browser: one job waited, GET returned 404, then the worker drained the job and downloaded Ada and Zoe.");
} finally {
    await browser.close();
}
"""


def check_browser(app, lesson, project):
    setup, work = blocks(section(lesson, "Try it"), "bash", indent="   ")
    exports = setup.splitlines()[:2]
    assert work.splitlines()[:2] == exports
    config = dict(line.removeprefix("export ").replace("'", "").split("=", 1) for line in exports)
    database = config["DATABASE_URL"].removeprefix("sqlite://").split("?")[0]
    previous = {key: os.environ.get(key) for key in config}
    os.environ.update(config)
    try:
        run(["laravel", "migrate"], app)
        worker = work.splitlines()[2].split()
        chapter7["check_browser"](app, project, BROWSER, [str(app), database, *worker])
    finally:
        for key, value in previous.items():
            if value is None:
                del os.environ[key]
            else:
                os.environ[key] = value


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--project", type=Path, required=True, help="Completed Chapter 2 app with frontend dependencies")
    cli.add_argument("--reference", type=Path, required=True, help="CRM checkout with the chapter tags")
    args = cli.parse_args()
    lesson = (ROOT / LESSON).read_text()
    old = run(["git", "show", f"{BASELINE}:{LESSON}"], ROOT)
    counts = [
        sum(len(blocks(section(source, heading), language))
            for heading in ("Build it", "Verify it") for language in ("rust", "tsx"))
        for source in (old, lesson)
    ]
    assert counts == [0, 14], counts
    print(f"Rust and TSX blocks in Build it and Verify it: {counts[0]} → {counts[1]}")

    with tempfile.TemporaryDirectory(prefix="harbour-chapter-13-") as tmp:
        app = Path(tmp) / "working-app"
        chapter5["prepare_project"](args.project, app)
        chapter5["check_walkthrough"](app, (ROOT / chapter5["LESSON"]).read_text())
        for chapter, build_name in ((chapter6, "check_upgrade"), (chapter7, "apply_build"),
                                    (chapter8, "apply_build"), (chapter9, "check_upgrade"),
                                    (chapter10, "apply_build"), (chapter11, "apply_build"),
                                    (chapter12, "apply_build")):
            source = (ROOT / chapter["LESSON"]).read_text()
            chapter[build_name](app, source, args.reference)
            chapter["check_exercise"](app, source)
        apply_build(app, lesson, args.reference)
        check_tests(app, lesson)
        compare(app, args.reference)
        output = run(["cargo", "test", "--locked"], app)
        totals = re.findall(r"test result: ok\. (\d+) passed; 0 failed", output)
        assert sum(map(int, totals)) == 38, output
        print("Final Cargo suite: 38 tests passed")
        check_browser(app, lesson, args.project)


if __name__ == "__main__":
    main()
