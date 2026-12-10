"""Replay Chapter 10, compare test coverage and verify the pipeline in Chromium."""

import argparse
import re
import runpy
import tempfile
import textwrap
from pathlib import Path


HERE = Path(__file__).resolve().parent
chapter9 = runpy.run_path(str(HERE / "verify-chapter-09.py"))
chapter8, chapter7, chapter6, chapter5 = (
    chapter9[name] for name in ("chapter8", "chapter7", "chapter6", "chapter5")
)
ROOT, CHAPTERS = chapter9["ROOT"], chapter9["CHAPTERS"]
run, section, blocks, append, replace_once = (
    chapter9[name] for name in ("run", "section", "blocks", "append", "replace_once")
)
LESSON = CHAPTERS / "10-deals.md"
BASELINE = "eae13832303da43967f02800347d82647f3fafb7"
EXERCISE = "an_editor_can_only_move_deals_in_their_own_workspace"
COMMAND = ["cargo", "test", "--locked", "--test", "pipeline"]


def apply_build(app, lesson, reference):
    build = section(lesson, "Build it")
    migration, derives, deal, exports, handler, route_import, routes = blocks(build, "rust")
    board, link = blocks(build, "tsx")
    files = {
        "database/migrations/2026_12_02_040000_create_deals.rs": migration,
        "src/models/deal.rs": deal,
        "src/http/handlers/deals.rs": handler,
        "resources/js/pages/Crm/Deals.tsx": board,
    }
    for relative, source in files.items():
        (app / relative).write_text(source)
    append(app / "src/models/mod.rs", exports)
    stage = app / "src/crm/deal_stage.rs"
    previous = "#[derive(Clone, Copy, Debug, PartialEq, Eq)]\n"
    stage.write_text(replace_once(stage.read_text(), previous, derives))
    tagged = run(["git", "show", "v0.3.0-chapter-10:src/crm/deal_stage.rs"], reference)
    assert stage.read_text().split("pub enum DealStage", 1)[0] == tagged.split("pub enum DealStage", 1)[0]

    handlers = app / "src/http/handlers/mod.rs"
    handlers.write_text(replace_once(handlers.read_text(), "pub mod welcome;", "pub mod deals;\npub mod welcome;"))
    web = app / "src/routes/web.rs"
    before = "use crate::http::handlers::{auth, companies, contacts, dashboard, welcome};\n"
    source = replace_once(web.read_text(), before, route_import)
    anchor = '        route.post("/logout", auth::destroy);\n'
    web.write_text(replace_once(source, anchor, textwrap.indent(routes, "        ") + anchor))
    dashboard = app / "resources/js/pages/Crm/Dashboard.tsx"
    anchor = "            <p>{can_edit ? 'Editor' : 'Viewer'}</p>\n"
    dashboard.write_text(replace_once(dashboard.read_text(), anchor, textwrap.indent(link, "            ") + anchor))
    for relative in (*files, "src/models/mod.rs", "src/http/handlers/mod.rs", "src/routes/web.rs",
                     "resources/js/pages/Crm/Dashboard.tsx"):
        original = run(["git", "show", f"v0.3.0-chapter-10:{relative}"], reference)
        assert (app / relative).read_text() == original, relative
    migrate = blocks(section(lesson, "Verify it"), "bash")[1].splitlines()[0]
    run(migrate.split(), app)


def check_exercise(app, lesson):
    verify = section(lesson, "Verify it")
    test, = blocks(verify, "rust")
    command = blocks(verify, "bash")[0].split()
    assert command == COMMAND
    target = app / "tests/pipeline.rs"
    target.write_text(test)
    assert "3 passed" in run(command, app)
    exercise = section(lesson, "Try it")
    starter, = blocks(exercise, "rust", indent="   ")
    answer, = blocks(exercise, "rust")
    append(target, starter)
    output = run(command + [EXERCISE], app, status=101)
    assert f"test {EXERCISE} ... FAILED" in output and "404" in output, output
    original = '.assert_redirect_to("/crm/deals");'
    own_move, other_move = starter.rsplit(original, 1)
    assert original in own_move
    target.write_text(test + "\n" + own_move + answer.strip() + other_move)
    assert "4 passed" in run(command, app)
    print("The North move succeeded and the South move returned 404; both saved-stage assertions passed.")


def compare(app, reference):
    old = app / "tests/pipeline_baseline.rs"
    old.write_text(run(["git", "show", "chapter-10:tests/pipeline.rs"], reference))
    baseline = COMMAND[:-1] + [old.stem]
    assert "1 passed" in run(baseline, app)
    assert "4 passed" in run(COMMAND, app)

    handler = app / "src/http/handlers/deals.rs"
    source = handler.read_text()
    trials = [
        ("new deals start in Qualified", "stage: DealStage::Prospect,", "stage: DealStage::Qualified,", True),
        ("negative amounts are accepted", "min_value(0), ", "", True),
        ("amounts above the maximum are accepted", ", max_value(1000000000)", "", False),
        ("the board lists deals from both teams",
         "        .filter(Deal::workspace_id.eq(user.require_workspace()?))\n", "", False),
        ("moving a deal ignores workspace scope",
         "    let mut deal = Deal::query()\n        .filter(Deal::id.eq(id) & Deal::workspace_id.eq(user.editor_workspace()?))",
         "    user.editor_workspace()?;\n    let mut deal = Deal::query()\n        .filter(Deal::id.eq(id))", False),
        ("a viewer can move a deal", "Deal::workspace_id.eq(user.editor_workspace()?)",
         "Deal::workspace_id.eq(user.require_workspace()?)", False),
    ]
    for label, before, after, caught_before in trials:
        handler.write_text(replace_once(source, before, after))
        for command, total, catches in ((baseline, 1, caught_before), (COMMAND, 4, True)):
            result = run(command, app, status=101 if catches else 0)
            assert f"running {total} test" in result
            assert ("test result: FAILED" if catches else f"{total} passed") in result
        handler.write_text(source)
        print(f"{label}: original {'caught' if caught_before else 'missed'}, revised caught")
    old.unlink()
    print("Seeded pipeline faults detected: 2/6 → 6/6")


BROWSER = """
import assert from "node:assert/strict";
import { chromium } from "playwright";
const base = process.argv[1];
const browser = await chromium.launch({channel: "chrome"});

async function openDeals(role) {
    const context = await browser.newContext();
    const page = await context.newPage();
    await page.goto(base + "/crm");
    await page.waitForURL(base + "/login");
    await page.getByLabel("Email").fill(role + "@example.test");
    await page.getByLabel("Password").fill("harbour-local-demo");
    await page.getByRole("button", {name: "Sign in"}).click();
    await page.waitForURL(base + "/crm");
    await page.getByRole("link", {name: "Deals", exact: true}).click();
    await page.waitForURL(base + "/crm/deals");
    await page.getByRole("heading", {name: "Deals", exact: true}).waitFor();
    return page;
}

function renewalIn(page, stage) {
    const column = page.locator("section").filter({has: page.getByRole("heading", {name: stage})});
    return column.locator("article").filter({hasText: "Harbour renewal"});
}

try {
    const editor = await openDeals("editor");
    await editor.getByLabel("Deal name").fill("Harbour renewal");
    await editor.getByLabel("Amount in AUD cents").fill("12500");
    await editor.getByRole("button", {name: "Add deal"}).click();
    const prospect = renewalIn(editor, /^prospect$/i);
    const qualified = renewalIn(editor, /^qualified$/i);
    const won = renewalIn(editor, /^won$/i);
    await prospect.getByText("$125.00", {exact: true}).waitFor();
    await prospect.getByLabel("Stage").selectOption("qualified");
    await prospect.getByRole("button", {name: "Move"}).click();
    await qualified.getByText("$125.00", {exact: true}).waitFor();
    await qualified.getByLabel("Stage").selectOption("won");
    await qualified.getByRole("button", {name: "Move"}).click();
    await won.getByText("$125.00", {exact: true}).waitFor();
    await editor.reload();
    await won.getByText("$125.00", {exact: true}).waitFor();
    assert.equal(await prospect.count(), 0);
    assert.equal(await qualified.count(), 0);
    console.log("Editor: Prospect → Qualified → Won, $125.00 at every stage and after reload.");

    const viewer = await openDeals("viewer");
    await renewalIn(viewer, /^won$/i).getByText("$125.00", {exact: true}).waitFor();
    assert.equal(await viewer.getByRole("button", {name: /^(Add deal|Move)$/}).count(), 0);
    console.log("Viewer: the saved Won deal was visible with no write controls.");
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
    assert counts == [1, 10], counts
    print(f"Rust and TSX blocks in Build it and Verify it: {counts[0]} → {counts[1]}")

    with tempfile.TemporaryDirectory(prefix="harbour-chapter-10-") as tmp:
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
        companies = (ROOT / chapter9["LESSON"]).read_text()
        chapter9["check_upgrade"](app, companies, args.reference)
        chapter9["check_exercise"](app, companies)
        apply_build(app, lesson, args.reference)
        check_exercise(app, lesson)
        compare(app, args.reference)
        output = run(["cargo", "test", "--locked"], app)
        totals = re.findall(r"test result: ok\. (\d+) passed; 0 failed", output)
        assert sum(map(int, totals)) == 28, output
        print("Final Cargo suite: 28 tests passed")
        chapter7["check_browser"](app, args.project, BROWSER)


if __name__ == "__main__":
    main()
