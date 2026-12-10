"""Replay Chapter 12, compare tests and verify both contact-feed pages in Chromium."""

import argparse
import re
import runpy
import tempfile
import textwrap
from pathlib import Path


HERE = Path(__file__).resolve().parent
chapter11 = runpy.run_path(str(HERE / "verify-chapter-11.py"))
chapter10, chapter9, chapter8, chapter7, chapter6, chapter5 = (
    chapter11[name] for name in ("chapter10", "chapter9", "chapter8", "chapter7", "chapter6", "chapter5")
)
ROOT, CHAPTERS = chapter11["ROOT"], chapter11["CHAPTERS"]
run, section, blocks, append, replace_once = (
    chapter11[name] for name in ("run", "section", "blocks", "append", "replace_once")
)
LESSON = CHAPTERS / "12-json-over-http.md"
BASELINE = "06dbe2f43f477a7890326df70dd0d53ba5d1f017"
EXERCISE = "two_pages_have_disjoint_rows_and_one_workspace_total"
COMMAND = ["cargo", "test", "--locked", "--test", "contact_feed"]


def apply_build(app, lesson, reference):
    build = section(lesson, "Build it")
    summary, export, handler, route_import, route = blocks(build, "rust")
    link, = blocks(build, "tsx")
    contact = app / "src/models/contact.rs"
    append(contact, summary)
    models = app / "src/models/mod.rs"
    models.write_text(replace_once(models.read_text(), "pub use contact::Contact;\n", export))
    handler_file = app / "src/http/handlers/contact_feed.rs"
    handler_file.write_text(handler)
    handlers = app / "src/http/handlers/mod.rs"
    handlers.write_text(replace_once(handlers.read_text(), "pub mod contacts;", "pub mod contact_feed;\npub mod contacts;"))
    web = app / "src/routes/web.rs"
    previous = "use crate::http::handlers::{auth, companies, contacts, dashboard, deals, task_completions, tasks, welcome};\n"
    source = replace_once(web.read_text(), previous, route_import)
    anchor = '        route.get("/crm/contacts", contacts::index);\n'
    web.write_text(replace_once(source, anchor, anchor + textwrap.indent(route, "        ")))
    page = app / "resources/js/pages/Crm/Contacts.tsx"
    anchor = '        <CrmScreen title="Contacts">\n'
    page.write_text(replace_once(page.read_text(), anchor, anchor + textwrap.indent(link, "            ")))
    for path in (contact, models, handler_file, handlers, web, page):
        relative = path.relative_to(app)
        original = run(["git", "show", f"v0.3.0-chapter-12:{relative}"], reference)
        assert path.read_text() == original, relative


def check_exercise(app, lesson):
    verify = section(lesson, "Verify it")
    test, = blocks(verify, "rust")
    assert blocks(verify, "bash")[0].split() == COMMAND
    target = app / "tests/contact_feed.rs"
    target.write_text(test)
    assert "2 passed" in run(COMMAND, app)

    exercise = section(lesson, "Try it")
    starter, = blocks(exercise, "rust", indent="   ")
    answer, = blocks(exercise, "rust")
    append(target, starter)
    output = run(COMMAND + [EXERCISE], app, status=101)
    assert f"test {EXERCISE} ... FAILED" in output
    assert "left: Number(21)" in output and "right: 22" in output, output
    fixed = replace_once(starter, 'assert_eq!(json["total"], 22);', answer.strip())
    target.write_text(test + "\n" + fixed)
    assert "3 passed" in run(COMMAND, app)
    print("The global total assertion failed; all North IDs and the total of 21 passed on both pages.")


def compare(app, reference):
    old = app / "tests/contact_feed_baseline.rs"
    old.write_text(run(["git", "show", "chapter-12:tests/contact_feed.rs"], reference))
    baseline = COMMAND[:-1] + [old.stem]
    assert "1 passed" in run(baseline, app)
    assert "3 passed" in run(COMMAND, app)

    handler = app / "src/http/handlers/contact_feed.rs"
    summary = app / "src/models/contact.rs"
    trials = [
        ("names sort in reverse", handler, ".order_by(Contact::name.asc())", ".order_by(Contact::name.desc())", True),
        ("page size grows to 25", handler, ".paginate(20)", ".paginate(25)", False),
        ("page two repeats page one", handler, ".paginate(20)", ".paginate(20).page(1u64)", False),
        ("the response overstates the total", handler, "    Ok(Json(page))",
         "    let (total, size, current) = (page.total() + 1, page.per_page(), page.current_page());\n"
         "    Ok(Json(Paginator::new(page.into_items(), total, size, current)))", False),
        ("identical names use reverse ID order", handler, ".order_by(Contact::id.asc())",
         ".order_by(Contact::id.desc())", False),
        ("the summary drops saved company IDs", summary, "company_id: contact.company_id,",
         "company_id: None,", False),
    ]
    for label, path, before, after, caught_before in trials:
        source = path.read_text()
        path.write_text(replace_once(source, before, after))
        for command, total, catches in ((baseline, 1, caught_before), (COMMAND, 3, True)):
            result = run(command, app, status=101 if catches else 0)
            assert f"running {total} test" in result
            assert ("test result: FAILED" if catches else f"{total} passed") in result
        path.write_text(source)
        print(f"{label}: original {'caught' if caught_before else 'missed'}, revised caught")
    old.unlink()
    print("Seeded feed faults detected: 1/6 → 6/6")


BROWSER = """
import assert from "node:assert/strict";
import { chromium } from "playwright";
const base = process.argv[1];
const browser = await chromium.launch({channel: "chrome"});
try {
    const guest = await browser.newContext();
    const denied = await guest.request.get(base + "/crm/contacts.json", {headers: {Accept: "application/json"}});
    assert.equal(denied.status(), 401);
    await guest.close();

    const page = await browser.newPage();
    await page.goto(base + "/crm");
    await page.waitForURL(base + "/login");
    await page.getByLabel("Email").fill("viewer@example.test");
    await page.getByLabel("Password").fill("harbour-local-demo");
    await page.getByRole("button", {name: "Sign in"}).click();
    await page.waitForURL(base + "/crm");
    await page.getByRole("link", {name: "Contacts", exact: true}).click();
    await page.waitForURL(base + "/crm/contacts");

    const firstResponse = page.waitForResponse(response => response.url() === base + "/crm/contacts.json");
    await page.getByRole("link", {name: "Contact feed (JSON)"}).click();
    await page.waitForURL(base + "/crm/contacts.json");
    const feedResponse = await firstResponse;
    assert.equal(feedResponse.status(), 200);
    const first = await feedResponse.json();
    assert.equal(first.current_page, 1);
    assert.equal(first.total, 21);
    assert.equal(first.data.length, 20);
    assert.equal(first.data.at(-1).email, "page-20@example.test");

    const next = new URL(first.next_page_url, base);
    assert.equal(next.origin, base);
    assert.equal(next.pathname, "/crm/contacts.json");
    assert.equal(next.searchParams.get("page"), "2");
    const secondResponse = await page.goto(next.href);
    assert.equal(secondResponse.status(), 200);
    const second = await secondResponse.json();
    assert.equal(second.current_page, 2);
    assert.equal(second.total, 21);
    assert.equal(second.data.length, 1);
    assert.equal(second.data[0].email, "page-21@example.test");
    assert.equal(second.next_page_url, null);
    const rows = first.data.concat(second.data);
    assert.equal(new Set(rows.map(row => row.id)).size, 21);
    assert.ok(rows.every(row => row.email !== "south@example.test"));
    console.log("Browser: 20 + 1 distinct North rows, total 21 on both pages, South absent, guest JSON 401.");
} finally {
    await browser.close();
}
"""


def check_browser(app, lesson, project):
    _, fixture = blocks(section(lesson, "Verify it"), "bash")
    run(["bash", "-ec", fixture], app)
    env = app / ".env"
    original = "DATABASE_URL=sqlite://storage/app/database.sqlite?mode=rwc"
    rehearsal = "DATABASE_URL=sqlite://storage/app/contact-feed-rehearsal.sqlite?mode=rwc"
    env.write_text(replace_once(env.read_text(), original, rehearsal))
    chapter7["check_browser"](app, project, BROWSER)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--project", type=Path, required=True, help="Completed Chapter 2 app with frontend dependencies")
    cli.add_argument("--reference", type=Path, required=True, help="CRM checkout with the chapter tags")
    args = cli.parse_args()
    lesson = (ROOT / LESSON).read_text()
    old = run(["git", "show", f"{BASELINE}:{LESSON}"], ROOT)
    counts = [
        sum(len(re.findall(r"^[ \t]*```(?:rust|tsx)$", section(text, heading), flags=re.M))
            for heading in ("Build it", "Verify it"))
        for text in (old, lesson)
    ]
    assert counts == [1, 7], counts
    print(f"Rust and TSX blocks in Build it and Verify it: {counts[0]} → {counts[1]}")

    with tempfile.TemporaryDirectory(prefix="harbour-chapter-12-") as tmp:
        app = Path(tmp) / "working-app"
        chapter5["prepare_project"](args.project, app)
        chapter5["check_walkthrough"](app, (ROOT / chapter5["LESSON"]).read_text())
        for chapter, build_name in ((chapter6, "check_upgrade"), (chapter7, "apply_build"),
                                    (chapter8, "apply_build"), (chapter9, "check_upgrade"),
                                    (chapter10, "apply_build"), (chapter11, "apply_build")):
            source = (ROOT / chapter["LESSON"]).read_text()
            chapter[build_name](app, source, args.reference)
            chapter["check_exercise"](app, source)
        apply_build(app, lesson, args.reference)
        check_exercise(app, lesson)
        compare(app, args.reference)
        output = run(["cargo", "test", "--locked"], app)
        totals = re.findall(r"test result: ok\. (\d+) passed; 0 failed", output)
        assert sum(map(int, totals)) == 35, output
        print("Final Cargo suite: 35 tests passed")
        check_browser(app, lesson, args.project)


if __name__ == "__main__":
    main()
