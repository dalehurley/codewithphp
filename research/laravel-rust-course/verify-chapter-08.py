"""Replay Chapter 8, compare regression detection and exercise both browser roles."""

import argparse
import re
import runpy
import tempfile
import textwrap
from pathlib import Path


HERE = Path(__file__).resolve().parent
chapter7 = runpy.run_path(str(HERE / "verify-chapter-07.py"))
chapter6, chapter5 = chapter7["chapter6"], chapter7["chapter5"]
ROOT, CHAPTERS = chapter7["ROOT"], chapter7["CHAPTERS"]
run, section, blocks, append, replace_once = (
    chapter7[name] for name in ("run", "section", "blocks", "append", "replace_once")
)
LESSON = CHAPTERS / "08-contacts.md"
BASELINE = "def51a3efc21dfedf407d73640c44934f1cb6e96"
EXERCISE = "new_contacts_belong_to_the_editors_workspace"
CONTACTS = ["cargo", "test", "--locked", "--test", "contacts"]


def apply_build(app, lesson, reference):
    build = section(lesson, "Build it")
    migration, model, export, handler, handler_export, route_import, routes = blocks(build, "rust")
    screen, contacts, link = blocks(build, "tsx")
    support, _ = blocks(section(lesson, "Verify it"), "rust")
    files = {
        "database/migrations/2026_12_02_020000_create_contacts.rs": migration,
        "src/models/contact.rs": model,
        "src/http/handlers/contacts.rs": handler,
        "resources/js/components/CrmScreen.tsx": screen,
        "resources/js/pages/Crm/Contacts.tsx": contacts,
        "tests/support/mod.rs": support,
    }
    for relative, code in files.items():
        path = app / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(code)
    append(app / "src/models/mod.rs", export)
    handlers = app / "src/http/handlers/mod.rs"
    marker = "pub mod auth;\n"
    handlers.write_text(replace_once(handlers.read_text(), marker, marker + handler_export))
    web = app / "src/routes/web.rs"
    web_code = replace_once(
        web.read_text(), "use crate::http::handlers::{auth, dashboard, welcome};\n", route_import
    )
    marker = '        route.get("/crm", dashboard::show);\n'
    web.write_text(replace_once(web_code, marker, marker + textwrap.indent(routes, "        ")))
    dash = app / "resources/js/pages/Crm/Dashboard.tsx"
    dash_code = replace_once(dash.read_text(), "{ Form, Head }", "{ Form, Head, Link }")
    marker = "            <p>{can_edit ? 'Editor' : 'Viewer'}</p>\n"
    dash.write_text(replace_once(dash_code, marker, marker + textwrap.indent(link, "            ")))
    for relative in (*files, "src/models/mod.rs", "src/http/handlers/mod.rs",
                     "src/routes/web.rs", "resources/js/pages/Crm/Dashboard.tsx"):
        original = run(["git", "show", f"v0.3.0-chapter-08:{relative}"], reference)
        assert (app / relative).read_text() == original, relative
    run(["laravel", "migrate"], app)


def check_exercise(app, lesson):
    _, tests = blocks(section(lesson, "Verify it"), "rust")
    target = app / "tests/contacts.rs"
    target.write_text(tests)
    assert "3 passed" in run(CONTACTS, app)
    exercise = section(lesson, "Try it")
    starter, = blocks(exercise, "rust", indent="   ")
    answer, = blocks(exercise, "rust")
    append(target, starter)
    output = run(CONTACTS + [EXERCISE], app, status=101)
    assert f"test {EXERCISE} ... FAILED" in output
    assert "ada@example.test" in output and "workspace_id" in output, output
    old = starter[starter.index("    app.assert_database_has("):starter.index("    Ok(())")]
    fixed = replace_once(starter, old, textwrap.indent(answer, "    "))
    target.write_text(tests + "\n" + fixed)
    assert "4 passed" in run(CONTACTS, app)
    print("The submitted workspace expectation failed; the editor workspace assertion passed.")


def compare(app, reference):
    old = app / "tests/contacts_baseline.rs"
    old.write_text(run(["git", "show", "chapter-08:tests/contacts.rs"], reference))
    baseline = CONTACTS[:-1] + [old.stem]
    assert "2 passed" in run(baseline, app)
    assert "4 passed" in run(CONTACTS, app)

    handler = app / "src/http/handlers/contacts.rs"
    verified = handler.read_text()
    trials = [
        ("email case is kept", "    #[transform(lowercase)]\n", "", True),
        ("malformed emails are accepted", "#[validate(required, email, max_length(254))]",
         "#[validate(required, max_length(254))]", True),
        ("contacts from both teams are listed",
         "        .filter(Contact::workspace_id.eq(user.require_workspace()?))\n", "", False),
        ("identical names use reverse ID order",
         "        .order_by(Contact::id.asc())", "        .order_by(Contact::id.desc())", False),
        ("the create path changes the case of the contact name",
         "name: name.into_string(),", "name: name.into_string().to_uppercase(),", False),
        ("updating a contact ignores workspace scope",
         "    let mut contact = Contact::in_workspace(id, user.editor_workspace()?).await?;",
         "    user.editor_workspace()?;\n    let mut contact = Contact::find_or_fail(id).await?;", False),
    ]
    for label, before, after, caught_before in trials:
        handler.write_text(replace_once(verified, before, after))
        for command, total, catches in ((baseline, 2, caught_before), (CONTACTS, 4, True)):
            result = run(command, app, status=101 if catches else 0)
            assert f"running {total} tests" in result
            assert ("test result: FAILED" if catches else f"{total} passed") in result
        handler.write_text(verified)
        print(f"{label}: original {'caught' if caught_before else 'missed'}, revised caught")
    old.unlink()
    print("Seeded contact faults detected: 2/6 → 6/6")


BROWSER = """
import assert from "node:assert/strict";
import { chromium } from "playwright";
const base = process.argv[1];
const browser = await chromium.launch({channel: "chrome"});

async function openContacts(role) {
    const context = await browser.newContext();
    const page = await context.newPage();
    await page.goto(base + "/crm");
    await page.waitForURL(base + "/login");
    await page.getByLabel("Email").fill(role + "@example.test");
    await page.getByLabel("Password").fill("harbour-local-demo");
    await page.getByRole("button", {name: "Sign in"}).click();
    await page.waitForURL(base + "/crm");
    await page.getByRole("link", {name: "Contacts", exact: true}).click();
    await page.waitForURL(base + "/crm/contacts");
    await page.getByRole("heading", {name: "Contacts", exact: true}).waitFor();
    return page;
}

try {
    const editor = await openContacts("editor");
    await editor.getByLabel("Name").fill("Ada Nguyen");
    await editor.getByLabel("Email").fill("ada@example.test");
    await editor.getByRole("button", {name: "Add contact"}).click();
    const card = editor.locator("article").filter({hasText: "Ada Nguyen"});
    await card.getByText("ada@example.test", {exact: true}).waitFor();
    await card.getByLabel("Email").fill("ada.new@example.test");
    await card.getByRole("button", {name: "Save changes"}).click();
    await card.getByText("ada.new@example.test", {exact: true}).waitFor();
    await editor.reload();
    await card.getByText("ada.new@example.test", {exact: true}).waitFor();

    const viewer = await openContacts("viewer");
    await viewer.getByText("ada.new@example.test", {exact: true}).waitFor();
    assert.equal(await viewer.getByRole("button", {name: /Add contact|Save changes|Delete/}).count(), 0);
    console.log("Viewer saw the persisted email with zero write controls.");

    await card.getByRole("button", {name: "Delete Ada Nguyen"}).click();
    await editor.getByText("No contacts yet.").waitFor();
    await editor.reload();
    await editor.getByText("No contacts yet.").waitFor();
    console.log("Editor created, updated and deleted Ada; the edit and deletion survived reloads.");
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
    assert counts == [1, 12], counts
    print(f"Rust and TSX blocks in Build it and Verify it: {counts[0]} → {counts[1]}")

    with tempfile.TemporaryDirectory(prefix="harbour-chapter-08-") as tmp:
        app = Path(tmp) / "working-app"
        chapter5["prepare_project"](args.project, app)
        chapter5["check_walkthrough"](app, (ROOT / chapter5["LESSON"]).read_text())
        previous = (ROOT / chapter6["LESSON"]).read_text()
        chapter6["check_upgrade"](app, previous, args.reference)
        chapter6["check_exercise"](app, previous)
        auth = (ROOT / chapter7["LESSON"]).read_text()
        chapter7["apply_build"](app, auth, args.reference)
        chapter7["check_exercise"](app, auth)
        apply_build(app, lesson, args.reference)
        check_exercise(app, lesson)
        compare(app, args.reference)
        output = run(["cargo", "test", "--locked"], app)
        totals = re.findall(r"test result: ok\. (\d+) passed; 0 failed", output)
        assert sum(map(int, totals)) == 20, output
        print("Final Cargo suite: 20 tests passed")
        chapter7["check_browser"](app, args.project, BROWSER)


if __name__ == "__main__":
    main()
