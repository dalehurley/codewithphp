"""Replay Chapter 11, compare tests and check calendar dates in two browser zones."""

import argparse
import re
import runpy
import subprocess
import tempfile
import textwrap
from pathlib import Path


HERE = Path(__file__).resolve().parent
chapter10 = runpy.run_path(str(HERE / "verify-chapter-10.py"))
chapter9, chapter8, chapter7, chapter6, chapter5 = (
    chapter10[name] for name in ("chapter9", "chapter8", "chapter7", "chapter6", "chapter5")
)
ROOT, CHAPTERS = chapter10["ROOT"], chapter10["CHAPTERS"]
run, section, blocks, append, replace_once = (
    chapter10[name] for name in ("run", "section", "blocks", "append", "replace_once")
)
LESSON = CHAPTERS / "11-tasks.md"
BASELINE = "ad915fc9294f0380054fedc6d4adcae18b841e0a"
EXERCISE = "a_retry_keeps_the_first_completion_time"
COMMAND = ["cargo", "test", "--locked", "--test", "tasks"]


def apply_build(app, lesson, reference):
    build = section(lesson, "Build it")
    migration, model, exports, tasks, completion, route_import, routes = blocks(build, "rust")
    page, link = blocks(build, "tsx")
    files = {
        "database/migrations/2026_12_02_050000_create_tasks.rs": migration,
        "src/models/task.rs": model,
        "src/http/handlers/tasks.rs": tasks,
        "src/http/handlers/task_completions.rs": completion,
        "resources/js/pages/Crm/Tasks.tsx": page,
    }
    for relative, source in files.items():
        (app / relative).write_text(source)
    append(app / "src/models/mod.rs", exports)
    handlers = app / "src/http/handlers/mod.rs"
    handlers.write_text(replace_once(
        handlers.read_text(), "pub mod welcome;", "pub mod task_completions;\npub mod tasks;\npub mod welcome;"
    ))
    web = app / "src/routes/web.rs"
    previous = "use crate::http::handlers::{auth, companies, contacts, dashboard, deals, welcome};\n"
    source = replace_once(web.read_text(), previous, route_import)
    anchor = '        route.post("/logout", auth::destroy);\n'
    web.write_text(replace_once(source, anchor, textwrap.indent(routes, "        ") + anchor))
    dashboard = app / "resources/js/pages/Crm/Dashboard.tsx"
    anchor = "            <p>{can_edit ? 'Editor' : 'Viewer'}</p>\n"
    dashboard.write_text(replace_once(dashboard.read_text(), anchor, textwrap.indent(link, "            ") + anchor))
    for relative in (*files, "src/models/mod.rs", "src/http/handlers/mod.rs", "src/routes/web.rs",
                     "resources/js/pages/Crm/Dashboard.tsx"):
        original = run(["git", "show", f"v0.3.0-chapter-11:{relative}"], reference)
        assert (app / relative).read_text() == original, relative
    migrate = blocks(section(lesson, "Verify it"), "bash")[1].splitlines()[0]
    run(migrate.split(), app)


def check_exercise(app, lesson):
    verify = section(lesson, "Verify it")
    tests, = blocks(verify, "rust")
    assert blocks(verify, "bash")[0].split() == COMMAND
    target = app / "tests/tasks.rs"
    target.write_text(tests)
    assert "3 passed" in run(COMMAND, app)
    exercise = section(lesson, "Try it")
    starter, = blocks(exercise, "rust", indent="   ")
    answer, = blocks(exercise, "rust")
    append(target, starter)
    output = run(COMMAND + [EXERCISE], app, status=101)
    assert f"test {EXERCISE} ... FAILED" in output
    assert "2027-01-12T02:00:00" in output and "2027-01-12T04:00:00" in output, output
    wrong = "assert_eq!(Task::find_or_fail(task.id).await?.completed_at, Some(retry));"
    fixed = replace_once(starter, wrong, answer.strip())
    target.write_text(tests + "\n" + fixed)
    assert "4 passed" in run(COMMAND, app)
    print("02:00 completion persisted after the 04:00 retry; both requests redirected successfully.")


def detects(command, count, app):
    result = subprocess.run(command, cwd=app, capture_output=True, text=True)
    output = result.stdout + result.stderr
    assert f"running {count} test" in output, output
    if result.returncode == 0:
        assert f"{count} passed" in output, output
        return False
    assert result.returncode == 101 and "test result: FAILED" in output, output
    return True


def compare(app, reference):
    old = app / "tests/tasks_baseline.rs"
    old_source = run(["git", "show", "chapter-11:tests/tasks.rs"], reference)
    old.write_text(old_source)
    baseline = COMMAND[:-1] + [old.stem]
    assert not detects(baseline, 1, app)
    assert not detects(COMMAND, 4, app)

    handler = app / "src/http/handlers/tasks.rs"
    completion = app / "src/http/handlers/task_completions.rs"
    trials = [
        ("due dates are sorted newest first", handler, "Task::due_on.asc()", "Task::due_on.desc()"),
        ("same-day tasks appear in reverse ID order", handler, "Task::id.asc()", "Task::id.desc()"),
        ("the page lists tasks from both teams", handler,
         "        .filter(Task::workspace_id.eq(user.require_workspace()?))\n", ""),
        ("a viewer can complete a task", completion, "let workspace = user.editor_workspace()?;",
         "let workspace = user.require_workspace()?;"),
        ("completing a task ignores workspace scope", completion,
         "Task::workspace_id.eq(workspace) & Task::id.eq(id)", "Task::id.eq(id)"),
        ("a retry rewrites the completion time", completion,
         "tasks.filter(Task::completed_at.is_null())", "tasks.filter(Task::id.eq(id))"),
    ]
    caught_before, caught_after = 0, 0
    for label, path, before, after in trials:
        source = path.read_text()
        path.write_text(replace_once(source, before, after))
        previous = detects(baseline, 1, app)
        current = detects(COMMAND, 4, app)
        caught_before += previous
        caught_after += current
        print(f"{label}: original {'caught' if previous else 'missed'}, revised {'caught' if current else 'missed'}")
        if label == "a retry rewrites the completion time":
            anchor = '    let url = format!("/crm/tasks/{}/completion", task.id);\n'
            old.write_text(replace_once(old_source, anchor, anchor + "    app.freeze_second();\n"))
            assert not detects(baseline, 1, app)
            assert detects(COMMAND, 4, app)
            print("Same-tick control: the original assertions passed with the flawed update; the two-clock exercise caught it.")
        path.write_text(source)
    old.unlink()
    assert caught_after == len(trials)
    print(f"Seeded task faults detected: {caught_before}/{len(trials)} → {caught_after}/{len(trials)}")


BROWSER = """
import assert from "node:assert/strict";
import { chromium } from "playwright";
const base = process.argv[1];
const browser = await chromium.launch({channel: "chrome"});

async function openTasks(role, timezoneId) {
    const context = await browser.newContext({timezoneId});
    const page = await context.newPage();
    await page.goto(base + "/crm");
    await page.waitForURL(base + "/login");
    await page.getByLabel("Email").fill(role + "@example.test");
    await page.getByLabel("Password").fill("harbour-local-demo");
    await page.getByRole("button", {name: "Sign in"}).click();
    await page.waitForURL(base + "/crm");
    await page.getByRole("link", {name: "Tasks", exact: true}).click();
    await page.waitForURL(base + "/crm/tasks");
    await page.getByRole("heading", {name: "Tasks", exact: true}).waitFor();
    assert.equal(await page.evaluate(() => Intl.DateTimeFormat().resolvedOptions().timeZone), timezoneId);
    return page;
}

async function assertCallDate(card) {
    const time = card.locator("time");
    await time.waitFor();
    assert.equal(await time.getAttribute("datetime"), "2027-01-12");
    assert.equal(await time.innerText(), "2027-01-12");
}

try {
    const editor = await openTasks("editor", "Australia/Sydney");
    for (const [title, date] of [["Send renewal quote", "2027-01-15"], ["Call Ada", "2027-01-12"]]) {
        await editor.getByLabel("Task", {exact: true}).fill(title);
        await editor.getByLabel("Due date", {exact: true}).fill(date);
        await editor.getByRole("button", {name: "Add task"}).click();
        await editor.getByRole("heading", {name: title, exact: true}).waitFor();
    }
    assert.deepEqual(await editor.locator("article h2").allTextContents(), ["Call Ada", "Send renewal quote"]);
    const editorCall = editor.locator("article").filter({hasText: "Call Ada"});
    await assertCallDate(editorCall);
    await editorCall.getByRole("button", {name: "Mark complete"}).click();
    await editorCall.getByText("Complete", {exact: true}).waitFor();
    await editor.reload();
    await editorCall.getByText("Complete", {exact: true}).waitFor();
    await assertCallDate(editorCall);
    console.log("Sydney: dates sorted correctly; Call Ada stayed complete and due 2027-01-12 after reload.");

    const viewer = await openTasks("viewer", "America/Los_Angeles");
    const viewerCall = viewer.locator("article").filter({hasText: "Call Ada"});
    await viewerCall.getByText("Complete", {exact: true}).waitFor();
    await assertCallDate(viewerCall);
    assert.equal(await viewer.getByRole("button", {name: /^(Add task|Mark complete)$/}).count(), 0);
    console.log("Los Angeles: the same task showed Complete and due 2027-01-12, with no write controls.");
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

    with tempfile.TemporaryDirectory(prefix="harbour-chapter-11-") as tmp:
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
        deals = (ROOT / chapter10["LESSON"]).read_text()
        chapter10["apply_build"](app, deals, args.reference)
        chapter10["check_exercise"](app, deals)
        apply_build(app, lesson, args.reference)
        check_exercise(app, lesson)
        compare(app, args.reference)
        output = run(["cargo", "test", "--locked"], app)
        totals = re.findall(r"test result: ok\. (\d+) passed; 0 failed", output)
        assert sum(map(int, totals)) == 32, output
        print("Final Cargo suite: 32 tests passed")
        chapter7["check_browser"](app, args.project, BROWSER)


if __name__ == "__main__":
    main()
