"""Replay the Chapter 6 upgrade, exercise and regression comparison."""

import argparse
import re
import runpy
import sqlite3
import textwrap
import tempfile
from contextlib import closing
from pathlib import Path


HERE = Path(__file__).resolve().parent
chapter5 = runpy.run_path(str(HERE / "verify-chapter-05.py"))
ROOT, CHAPTERS = chapter5["ROOT"], chapter5["CHAPTERS"]
run, section, blocks = (chapter5[name] for name in ("run", "section", "blocks"))
append, replace_once = (chapter5[name] for name in ("append", "replace_once"))
LESSON = CHAPTERS / "06-workspaces-and-migrations.md"
BASELINE = "b7e81ddb7f802f94495e0011b5232dd385c7e389"
EMAIL = "ada-rehearsal@example.test"
EXERCISE = "retiring_a_workspace_preserves_the_user"


def rows(app, query):
    path = app / "storage/app/workspace-rehearsal.sqlite"
    with closing(sqlite3.connect(f"file:{path}?mode=rw", uri=True)) as db:
        db.execute("PRAGMA query_only = ON")
        return db.execute(query).fetchall()


def check_upgrade(app, lesson, reference):
    build = section(lesson, "Build it")
    before, = blocks(build, "bash")
    verify, _ = blocks(section(lesson, "Verify it"), "bash")
    (app / ".env").write_text(
        "APP_ENV=local\nDB_CONNECTION=sqlite\n"
        "DATABASE_URL=sqlite://storage/app/database.sqlite?mode=rwc\n"
    )

    run(["bash", "-ec", before], app)
    assert not rows(app, "SELECT name FROM sqlite_master WHERE name = 'workspaces'")
    old_rows = rows(app, f"SELECT id, email FROM users WHERE email = '{EMAIL}'")
    assert len(old_rows) == 1, old_rows
    history = rows(app, "SELECT * FROM migrations")

    first, second, workspace, export, fields = blocks(build, "rust")
    replacements = {
        "database/migrations/2026_12_02_010000_create_workspaces.rs": first,
        "database/migrations/2026_12_02_010001_add_workspace_to_users.rs": second,
        "src/models/workspace.rs": workspace,
    }
    for relative, source in replacements.items():
        (app / relative).write_text(source)
    append(app / "src/models/mod.rs", export)
    user = app / "src/models/user.rs"
    previous = "    pub email: String,\n"
    user.write_text(replace_once(user.read_text(), previous, previous + textwrap.indent(fields, "    ")))
    for relative in (*replacements, "src/models/mod.rs", "src/models/user.rs"):
        expected = run(["git", "show", f"v0.3.0-chapter-06:{relative}"], reference)
        assert (app / relative).read_text() == expected, relative

    output = run(["bash", "-ec", verify], app)
    assert EMAIL in output and "NULL" in output, output
    migrated = rows(app, f"SELECT id, email, workspace_id, can_edit FROM users WHERE email = '{EMAIL}'")
    assert migrated == [(*old_rows[0], None, 0)], migrated
    updated_history = rows(app, "SELECT * FROM migrations")
    assert len(updated_history) == len(history) + 2
    command = verify.splitlines()[0]
    run(["bash", "-ec", command], app)
    assert rows(app, "SELECT * FROM migrations") == updated_history
    assert rows(app, f"SELECT id, email, workspace_id, can_edit FROM users WHERE email = '{EMAIL}'") == migrated
    run(["laravel", "migrate"], app)
    print("Existing user kept the same ID, a NULL workspace and edit flag 0. Two migrations added, zero reapplied.")


def check_exercise(app, lesson):
    verify = section(lesson, "Verify it")
    models, = blocks(verify, "rust")
    _, test_command = blocks(verify, "bash")
    target = app / "tests/workspaces.rs"
    target.write_text(models)
    assert "2 passed" in run(test_command.split(), app)

    exercise = section(lesson, "Try it")
    starter, = blocks(exercise, "rust", indent="   ")
    answer, = blocks(exercise, "rust")
    append(target, starter)
    command = test_command.split() + [EXERCISE]
    output = run(command, app, status=101)
    assert f"test {EXERCISE} ... FAILED" in output
    assert "workspace_id" in output and "null" in output.lower(), output
    corrected = replace_once(starter, "// Delete North here.", answer.strip())
    target.write_text(models + "\n" + corrected)
    assert "1 passed" in run(command, app)
    assert "3 passed" in run(test_command.split(), app)
    print("The retirement test failed before deleting North and passed with the printed delete call.")


def compare(app, reference):
    tests = app / "tests"
    old = tests / "workspaces_baseline.rs"
    old.write_text(run(["git", "show", "chapter-06:tests/workspaces.rs"], reference))
    command = ["cargo", "test", "--locked", "--test"]
    assert "1 passed" in run(command + [old.stem], app)
    assert "3 passed" in run(command + ["workspaces"], app)

    migrations = app / "database/migrations"
    create = migrations / "2026_12_02_010000_create_workspaces.rs"
    alter = migrations / "2026_12_02_010001_add_workspace_to_users.rs"
    trials = [
        ("edit defaults to true", alter, 'table.boolean("can_edit").default(false)',
         'table.boolean("can_edit").default(true)', True),
        ("duplicate workspace names allowed", create, 'table.string("name").unique()',
         'table.string("name")', False),
        ("dangling workspace links allowed", alter, ".constrained().null_on_delete()", "", False),
        ("deleting a workspace deletes its users", alter, ".null_on_delete()", ".cascade_on_delete()", False),
    ]
    for label, migration, before, after, old_catches in trials:
        source = migration.read_text()
        migration.write_text(replace_once(source, before, after))
        for suite, total, catches in ((old.stem, 1, old_catches), ("workspaces", 3, True)):
            output = run(command + [suite], app, status=101 if catches else 0)
            assert f"running {total} test" in output
            assert ("test result: FAILED" if catches else f"{total} passed") in output
        migration.write_text(source)
        print(f"{label}: original {'caught' if old_catches else 'missed'}, revised caught")
    old.unlink()
    print("Seeded schema faults detected: 1/4 → 4/4")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--project", type=Path, required=True, help="Completed Chapter 2 app")
    cli.add_argument("--reference", type=Path, required=True, help="CRM checkout with chapter-06 tag")
    args = cli.parse_args()
    lesson = (ROOT / LESSON).read_text()
    old = run(["git", "show", f"{BASELINE}:{LESSON}"], ROOT)
    counts = [
        sum(len(re.findall(r"^[ \t]*```rust$", section(text, heading), flags=re.M))
            for heading in ("Build it", "Verify it"))
        for text in (old, lesson)
    ]
    assert counts == [1, 6]
    print(run(["laravel", "--version"], args.project).strip())
    print(run(["rustc", "--version"], args.project).strip())
    print(f"Rust code blocks in Build it and Verify it: {counts[0]} → {counts[1]}")

    with tempfile.TemporaryDirectory(prefix="harbour-chapter-06-") as directory:
        app = Path(directory) / "working-app"
        chapter5["prepare_project"](args.project, app)
        chapter5_lesson = (ROOT / chapter5["LESSON"]).read_text()
        chapter5["check_walkthrough"](app, chapter5_lesson)
        check_upgrade(app, lesson, args.reference)
        check_exercise(app, lesson)
        compare(app, args.reference)
        output = run(["cargo", "test", "--locked"], app)
        totals = re.findall(r"test result: ok\. (\d+) passed; 0 failed", output)
        assert sum(map(int, totals)) == 12, output
        print("Final Cargo suite: 12 tests passed")


if __name__ == "__main__":
    main()
