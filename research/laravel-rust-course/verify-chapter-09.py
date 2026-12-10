"""Replay Chapter 9, compare test coverage and verify the company selector."""

import argparse
import re
import runpy
import sqlite3
import tempfile
import textwrap
from contextlib import closing
from pathlib import Path


HERE = Path(__file__).resolve().parent
chapter8 = runpy.run_path(str(HERE / "verify-chapter-08.py"))
chapter7, chapter6, chapter5 = (chapter8[name] for name in ("chapter7", "chapter6", "chapter5"))
ROOT, CHAPTERS = chapter8["ROOT"], chapter8["CHAPTERS"]
run, section, blocks, append, replace_once = (
    chapter8[name] for name in ("run", "section", "blocks", "append", "replace_once")
)
LESSON = CHAPTERS / "09-companies.md"
BASELINE = "b6f90ccd70e6fecb0239cb39479f238505437f39"
EMAIL = "ada-ch09@example.test"
EXERCISE = "a_foreign_company_leaves_the_current_assignment_intact"
COMMAND = ["cargo", "test", "--locked", "--test", "companies"]
CREATE = "database/migrations/2026_12_02_030000_create_companies.rs"
LINK = "database/migrations/2026_12_02_030001_add_company_to_contacts.rs"


def check_upgrade(app, lesson, reference):
    build = section(lesson, "Build it")
    seed, = blocks(build, "bash")
    run(["bash", "-ec", seed], app)
    path = app / "storage/app/database.sqlite"
    selection = "FROM contacts WHERE email = ?"
    with closing(sqlite3.connect(f"file:{path}?mode=rw", uri=True)) as db:
        db.execute("PRAGMA query_only = ON")
        before = db.execute("SELECT id, workspace_id, name, email " + selection, (EMAIL,)).fetchall()
        assert len(before) == 1
        assert "company_id" not in [row[1] for row in db.execute("PRAGMA table_info(contacts)")]

    create, link, company, exports, field, handler, route_import, routes, contacts = blocks(build, "rust")
    company_page, dashboard_link, contact_page = blocks(build, "tsx")
    files = {
        CREATE: create,
        LINK: link,
        "src/models/company.rs": company,
        "src/http/handlers/companies.rs": handler,
        "src/http/handlers/contacts.rs": contacts,
        "resources/js/pages/Crm/Companies.tsx": company_page,
        "resources/js/pages/Crm/Contacts.tsx": contact_page,
    }
    for relative, source in files.items():
        (app / relative).write_text(source)
    append(app / "src/models/mod.rs", exports)
    field_anchor = "    pub workspace_id: i64,\n"
    model = app / "src/models/contact.rs"
    model.write_text(replace_once(model.read_text(), field_anchor, field_anchor + textwrap.indent(field, "    ")))
    handlers = app / "src/http/handlers/mod.rs"
    handlers.write_text(replace_once(handlers.read_text(), "pub mod contacts;", "pub mod companies;\npub mod contacts;"))
    web = app / "src/routes/web.rs"
    source = replace_once(web.read_text(),
                          "use crate::http::handlers::{auth, contacts, dashboard, welcome};\n", route_import)
    anchor = '        route.get("/crm", dashboard::show);\n'
    web.write_text(replace_once(source, anchor, anchor + textwrap.indent(routes, "        ")))
    dashboard = app / "resources/js/pages/Crm/Dashboard.tsx"
    anchor = '            <Link className="underline" href="/crm/contacts">\n'
    dashboard.write_text(replace_once(dashboard.read_text(), anchor, textwrap.indent(dashboard_link, "            ") + anchor))
    for relative in (*files, "src/models/mod.rs", "src/models/contact.rs", "src/http/handlers/mod.rs",
                     "src/routes/web.rs", "resources/js/pages/Crm/Dashboard.tsx"):
        original = run(["git", "show", f"v0.3.0-chapter-09:{relative}"], reference)
        assert (app / relative).read_text() == original, relative

    upgrade, _ = blocks(section(lesson, "Verify it"), "bash")
    output = run(["bash", "-ec", upgrade], app)
    assert EMAIL in output and "NULL" in output, output
    with closing(sqlite3.connect(f"file:{path}?mode=rw", uri=True)) as db:
        db.execute("PRAGMA query_only = ON")
        after = db.execute("SELECT id, workspace_id, name, email, company_id " + selection, (EMAIL,)).fetchall()
    assert after == [(*before[0], None)], after
    print("Ada's ID, workspace, name and email survived the migration; company_id is NULL.")


def check_exercise(app, lesson):
    test, = blocks(section(lesson, "Verify it"), "rust")
    target = app / "tests/companies.rs"
    target.write_text(test)
    assert "3 passed" in run(COMMAND, app)
    exercise = section(lesson, "Try it")
    starter, = blocks(exercise, "rust", indent="   ")
    answer, = blocks(exercise, "rust")
    append(target, starter)
    output = run(COMMAND + [EXERCISE], app, status=101)
    assert f"test {EXERCISE} ... FAILED" in output and "404" in output, output
    fixed = replace_once(starter, '.assert_redirect_to("/crm/contacts");', answer.strip())
    target.write_text(test + "\n" + fixed)
    assert "4 passed" in run(COMMAND, app)
    print("South assignment failed with 404, and the corrected test found Ada's original North company.")


def compare(app, reference):
    original = run(["git", "show", "chapter-09:tests/contacts.rs"], reference)
    header = original.split("#[laravel::test]", 1)[0]
    anchor = "#[laravel::test]\nasync fn the_contact_company_must"
    old = app / "tests/companies_baseline.rs"
    old.write_text(header + anchor + original.split(anchor, 1)[1])
    baseline = COMMAND[:-1] + [old.stem]
    assert "1 passed" in run(baseline, app)
    assert "4 passed" in run(COMMAND, app)

    contacts = app / "src/http/handlers/contacts.rs"
    company = app / "src/models/company.rs"
    companies = app / "src/http/handlers/companies.rs"
    trials = [
        ("contact update drops company_id", contacts, "email: input.email,\n        company_id: input.company_id,",
         "email: input.email,", True),
        ("contact creation accepts a company from another workspace", contacts,
         "    validate_company(input.company_id, workspace_id).await?;\n", "", True),
        ("options list companies from both teams", company, "            .filter(Self::workspace_id.eq(workspace))\n",
         "", False),
        ("company names are listed in reverse order", company, ".order_by(Self::name.asc())",
         ".order_by(Self::name.desc())", False),
        ("deleting a company deletes its contacts", app / LINK, ".null_on_delete()", ".cascade_on_delete()", False),
        ("a viewer can create a company", companies, "user.editor_workspace()?", "user.require_workspace()?", False),
    ]
    for label, path, before, after, caught_before in trials:
        source = path.read_text()
        path.write_text(replace_once(source, before, after))
        for command, total, catches in ((baseline, 1, caught_before), (COMMAND, 4, True)):
            result = run(command, app, status=101 if catches else 0)
            assert f"running {total} test" in result
            assert ("test result: FAILED" if catches else f"{total} passed") in result
        path.write_text(source)
        print(f"{label}: original {'caught' if caught_before else 'missed'}, revised caught")
    old.unlink()
    print("Seeded company faults detected: 2/6 → 6/6")


BROWSER = """
import assert from "node:assert/strict";
import { chromium } from "playwright";
const base = process.argv[1];
const browser = await chromium.launch({channel: "chrome"});
try {
    const page = await browser.newPage();
    await page.goto(base + "/crm");
    await page.waitForURL(base + "/login");
    await page.getByLabel("Email").fill("editor@example.test");
    await page.getByLabel("Password").fill("harbour-local-demo");
    await page.getByRole("button", {name: "Sign in"}).click();
    await page.waitForURL(base + "/crm");

    await page.getByRole("link", {name: "Companies", exact: true}).click();
    await page.waitForURL(base + "/crm/companies");
    await page.getByLabel("Company name").fill("Northwind Studio");
    await page.getByRole("button", {name: "Add company"}).click();
    await page.getByRole("listitem").getByText("Northwind Studio", {exact: true}).waitFor();
    await page.getByRole("link", {name: "Workspace", exact: true}).click();
    await page.waitForURL(base + "/crm");
    await page.getByRole("link", {name: "Contacts", exact: true}).click();
    await page.waitForURL(base + "/crm/contacts");

    const ada = page.locator("article").filter({hasText: "ada-ch09@example.test"});
    const company = ada.getByLabel("Company");
    const save = ada.getByRole("button", {name: "Save changes"});
    const label = ada.locator(":scope > p").last();
    await label.filter({hasText: "No company"}).waitFor();
    assert.equal(await company.inputValue(), "");
    const [assigned] = await company.selectOption({label: "Northwind Studio"});
    await save.click();
    await label.filter({hasText: "Northwind Studio"}).waitFor();
    await page.reload();
    await label.filter({hasText: "Northwind Studio"}).waitFor();
    assert.equal(await company.inputValue(), assigned);

    await company.selectOption("");
    await save.click();
    await label.filter({hasText: "No company"}).waitFor();
    await page.reload();
    await label.filter({hasText: "No company"}).waitFor();
    assert.equal(await company.inputValue(), "");
    console.log("Browser: pre-migration Ada started unassigned; assignment and clearing both persisted after reload.");
} finally {
    await browser.close();
}
"""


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
    assert counts == [1, 13], counts
    print(f"Rust and TSX blocks in Build it and Verify it: {counts[0]} → {counts[1]}")

    with tempfile.TemporaryDirectory(prefix="harbour-chapter-09-") as tmp:
        app = Path(tmp) / "working-app"
        chapter5["prepare_project"](args.project, app)
        chapter5["check_walkthrough"](app, (ROOT / chapter5["LESSON"]).read_text())
        workspaces = (ROOT / chapter6["LESSON"]).read_text()
        chapter6["check_upgrade"](app, workspaces, args.reference)
        chapter6["check_exercise"](app, workspaces)
        sessions = (ROOT / chapter7["LESSON"]).read_text()
        chapter7["apply_build"](app, sessions, args.reference)
        chapter7["check_exercise"](app, sessions)
        contacts = (ROOT / chapter8["LESSON"]).read_text()
        chapter8["apply_build"](app, contacts, args.reference)
        chapter8["check_exercise"](app, contacts)
        check_upgrade(app, lesson, args.reference)
        check_exercise(app, lesson)
        compare(app, args.reference)
        output = run(["cargo", "test", "--locked"], app)
        totals = re.findall(r"test result: ok\. (\d+) passed; 0 failed", output)
        assert sum(map(int, totals)) == 24, output
        print("Final Cargo suite: 24 tests passed")
        chapter7["check_browser"](app, args.project, BROWSER)


if __name__ == "__main__":
    main()
