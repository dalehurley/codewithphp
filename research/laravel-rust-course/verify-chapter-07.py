"""Replay the Chapter 7 lesson, regression comparison and browser sessions."""

import argparse
import base64
import re
import runpy
import secrets
import socket
import subprocess
import tempfile
import textwrap
import time
from pathlib import Path
from urllib.request import urlopen


HERE = Path(__file__).resolve().parent
chapter6 = runpy.run_path(str(HERE / "verify-chapter-06.py"))
chapter5 = chapter6["chapter5"]
ROOT, CHAPTERS = chapter6["ROOT"], chapter6["CHAPTERS"]
run, section, blocks = (chapter6[name] for name in ("run", "section", "blocks"))
append, replace_once = (chapter6[name] for name in ("append", "replace_once"))
LESSON = CHAPTERS / "07-sessions-and-team-access.md"
BASELINE = "fa6a585adeb138fe3202b0ae998c04e251f4837b"
EXERCISE = "a_signed_in_user_without_a_workspace_is_forbidden"


def apply_build(app, lesson, reference):
    build = section(lesson, "Build it")
    user, dashboard, auth, exports, routes, history, seeder = blocks(build, "rust")
    login, page = blocks(build, "tsx")
    files = {
        "src/http/handlers/dashboard.rs": dashboard,
        "src/http/handlers/auth.rs": auth,
        "src/routes/web.rs": routes,
        "database/seeders/mod.rs": seeder,
        "resources/js/pages/Crm/Login.tsx": login,
        "resources/js/pages/Crm/Dashboard.tsx": page,
    }
    for path, code in files.items():
        location = app / path
        location.parent.mkdir(parents=True, exist_ok=True)
        location.write_text(code)

    append(app / "src/models/user.rs", user)
    handlers = app / "src/http/handlers/mod.rs"
    handlers.write_text(exports + handlers.read_text())
    inertia = app / "src/http/middleware/handle_inertia_requests.rs"
    anchor = "    fn error_page("
    inertia.write_text(replace_once(
        inertia.read_text(), anchor, textwrap.indent(history, "    ") + "\n" + anchor
    ))
    for path in (*files, "src/models/user.rs", "src/http/handlers/mod.rs",
                 "src/http/middleware/handle_inertia_requests.rs"):
        expected = run(["git", "show", f"v0.3.0-chapter-07:{path}"], reference)
        assert (app / path).read_text() == expected, path


def check_exercise(app, lesson):
    tests, = blocks(section(lesson, "Verify it"), "rust")
    checks, _ = blocks(section(lesson, "Verify it"), "bash")
    command = checks.split()
    target = app / "tests/team_access.rs"
    target.write_text(tests)
    assert "3 passed" in run(command, app)

    exercise = section(lesson, "Try it")
    starter, = blocks(exercise, "rust", indent="   ")
    answer, = blocks(exercise, "rust")
    append(target, starter)
    output = run(command + [EXERCISE], app, status=101)
    assert f"test {EXERCISE} ... FAILED" in output and "403" in output, output
    fixed = replace_once(starter, '.assert_redirect_to("/login");', answer.strip())
    target.write_text(tests + "\n" + fixed)
    assert "4 passed" in run(command, app)
    print("Ada's predicted redirect failed with 403; the worked assertion passed.")


def compare(app, reference):
    old_source = run(["git", "show", "chapter-07:tests/workspaces.rs"], reference)
    imports = old_source.split("#[laravel::test]", 1)[0]
    start = "#[laravel::test]\nasync fn a_guest_is_redirected"
    old = app / "tests/team_access_baseline.rs"
    old.write_text(imports + start + old_source.split(start, 1)[1])
    command = ["cargo", "test", "--locked", "--test"]
    assert "2 passed" in run(command + [old.stem], app)
    assert "4 passed" in run(command + ["team_access"], app)

    auth = app / "src/http/handlers/auth.rs"
    dashboard = app / "src/http/handlers/dashboard.rs"
    user = app / "src/models/user.rs"
    trials = [
        ("valid sign-in lands on the welcome page", auth,
         "Redirect::intended(super::dashboard::show, ())", 'Redirect::to("/")', True),
        ("unassigned user gets the wrong status", user,
         "self.workspace_id.ok_or_else(|| laravel::abort(403))",
         "self.workspace_id.ok_or_else(|| laravel::abort(404))", False),
        ("dashboard always shows North", dashboard, "workspace => workspace.name",
         'workspace => "North"', False),
        ("editor is shown as a viewer", dashboard, "can_edit => user.can_edit",
         "can_edit => false", False),
        ("editor check denies an assigned editor", user, "if !self.can_edit {",
         "if !self.can_edit || self.workspace_id.is_some() {", False),
    ]
    for label, path, before, after, old_catches in trials:
        source = path.read_text()
        path.write_text(replace_once(source, before, after))
        for suite, total, catches in ((old.stem, 2, old_catches), ("team_access", 4, True)):
            result = run(command + [suite], app, status=101 if catches else 0)
            assert f"running {total} tests" in result
            assert ("test result: FAILED" if catches else f"{total} passed") in result
        path.write_text(source)
        print(f"{label}: original {'caught' if old_catches else 'missed'}, revised caught")
    old.unlink()
    print("Seeded session and workspace faults detected: 1/5 → 5/5")


def check_browser(app, project, browser_program=None, browser_args=()):
    (app / "node_modules").symlink_to((project / "node_modules").resolve(), target_is_directory=True)
    run(["npm", "run", "types:check"], app)
    run(["npm", "run", "build"], app)
    with socket.socket() as address:
        address.bind(("127.0.0.1", 0))
        port = address.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    app_key = base64.b64encode(secrets.token_bytes(32)).decode()
    with (app / ".env").open("a") as env:
        env.write(f"APP_KEY=base64:{app_key}\nAPP_URL={url}\n")
    run(["laravel", "db:seed"], app)
    run(["cargo", "build", "--locked"], app)
    program = """
import assert from "node:assert/strict";
import { chromium } from "playwright";
const base = process.argv[1];
const browser = await chromium.launch({ channel: "chrome" });
try {
    for (const role of ["Editor", "Viewer"]) {
        const context = await browser.newContext();
        const page = await context.newPage();
        await page.goto(base + "/crm");
        await page.waitForURL(base + "/login");
        await page.getByLabel("Email").fill(role.toLowerCase() + "@example.test");
        await page.getByLabel("Password").fill("harbour-local-demo");
        await page.getByRole("button", { name: "Sign in" }).click();
        await page.waitForURL(base + "/crm");
        await page.getByRole("heading", { name: "Harbour Demo" }).waitFor();
        assert.ok(await page.getByText(role, { exact: true }).isVisible());
        await page.getByRole("button", { name: "Sign out" }).click();
        await page.waitForURL(base + "/login");
        await page.goto(base + "/crm");
        await page.waitForURL(base + "/login");
        console.log(role + ": sign-in, dashboard, sign-out and protected revisit passed");
        await context.close();
    }
} finally {
    await browser.close();
}
"""
    with tempfile.TemporaryFile(mode="w+") as log:
        server = subprocess.Popen(
            [str(app / "target/debug/laravel-rust-crm"), "serve", "--host", "127.0.0.1", "--port", str(port)],
            cwd=app, stdout=log, stderr=log,
        )
        try:
            for _ in range(80):
                if server.poll() is not None:
                    log.seek(0)
                    raise RuntimeError(log.read())
                try:
                    with urlopen(url + "/up", timeout=0.5) as response:
                        assert response.status == 200
                    break
                except OSError:
                    time.sleep(0.25)
            else:
                raise RuntimeError("Harbour did not start")
            command = ["node", "--input-type=module", "-e", browser_program or program, url, *browser_args]
            print(run(command, ROOT).strip())
        finally:
            server.terminate()
            server.wait(timeout=10)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--project", type=Path, required=True, help="Completed Chapter 2 project with frontend dependencies")
    cli.add_argument("--reference", type=Path, required=True, help="CRM checkout with the chapter tags")
    args = cli.parse_args()
    lesson = (ROOT / LESSON).read_text()
    old = run(["git", "show", f"{BASELINE}:{LESSON}"], ROOT)
    counts = [
        sum(len(blocks(section(text, heading), language))
            for heading in ("Build it", "Verify it") for language in ("rust", "tsx"))
        for text in (old, lesson)
    ]
    assert counts == [0, 10]
    print(f"Rust and TSX blocks in Build it and Verify it: {counts[0]} → {counts[1]}")

    with tempfile.TemporaryDirectory(prefix="harbour-chapter-07-") as tmp:
        app = Path(tmp) / "working-app"
        chapter5["prepare_project"](args.project, app)
        chapter5["check_walkthrough"](app, (ROOT / chapter5["LESSON"]).read_text())
        previous = (ROOT / chapter6["LESSON"]).read_text()
        chapter6["check_upgrade"](app, previous, args.reference)
        chapter6["check_exercise"](app, previous)
        apply_build(app, lesson, args.reference)
        check_exercise(app, lesson)
        compare(app, args.reference)
        output = run(["cargo", "test", "--locked"], app)
        totals = re.findall(r"test result: ok\. (\d+) passed; 0 failed", output)
        assert sum(map(int, totals)) == 16, output
        print("Final Cargo suite: 16 tests passed")
        check_browser(app, args.project)


if __name__ == "__main__":
    main()
