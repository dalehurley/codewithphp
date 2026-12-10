"""Replay Chapter 5 and compare its tests with the original checkpoint."""

import argparse
import re
import shutil
import subprocess
import tempfile
import textwrap
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CHAPTERS = Path("src/content/docs/series/laravel-rust-for-php-developers/chapters")
LESSON = CHAPTERS / "05-errors-traits-and-async.md"
BASELINE = "fd097f38cfea4a7a5946977690ebb36edace0657"


def run(args, cwd, status=0):
    result = subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    output = result.stdout + result.stderr
    if result.returncode != status:
        raise RuntimeError(f"{args} exited {result.returncode}, expected {status}\n{output}")
    return output


def section(lesson, heading):
    return lesson.split(f"\n## {heading}\n", 1)[1].split("\n## ", 1)[0]


def blocks(text, language, indent=""):
    pattern = rf"^{indent}```{language}\n(.*?)^{indent}```$"
    return [textwrap.dedent(block) for block in re.findall(pattern, text, flags=re.M | re.S)]


def append(path, code):
    path.write_text(path.read_text().rstrip() + "\n\n" + code)


def replace_once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new, 1)


def prepare_project(project, app):
    shutil.copytree(
        project, app,
        ignore=shutil.ignore_patterns(".git", ".env*", "target", "node_modules", "storage"),
    )
    chapter3 = (ROOT / CHAPTERS / "03-rust-types-and-cargo.md").read_text()
    stage, stage_module, crm_export = blocks(section(chapter3, "Build it"), "rust")
    stage_test, = blocks(section(chapter3, "Verify it"), "rust")
    chapter4 = (ROOT / CHAPTERS / "04-ownership-and-borrowing.md").read_text()
    name, name_module = blocks(section(chapter4, "Build it"), "rust")
    name_test, = blocks(section(chapter4, "Verify it"), "rust")
    preview, = blocks(section(chapter4, "Try it"), "rust", indent="   ")
    preview_fix, = blocks(section(chapter4, "Try it"), "rust")
    preview = replace_once(preview, "let original = name.as_str();", preview_fix.strip())

    crm = app / "src/crm"
    crm.mkdir()
    (crm / "deal_stage.rs").write_text(stage)
    (crm / "contact_name.rs").write_text(name)
    (crm / "mod.rs").write_text(stage_module + "\n" + name_module)
    append(app / "src/lib.rs", crm_export)
    (app / "tests/deal_stage.rs").write_text(stage_test)
    (app / "tests/contact_name.rs").write_text(name_test + "\n" + preview)


def check_walkthrough(app, lesson):
    parser, public_export, route_import, handler, registration = blocks(
        section(lesson, "Build it"), "rust"
    )
    parser_file = app / "src/crm/deal_stage.rs"
    route_file = app / "src/routes/api.rs"
    append(parser_file, parser)
    append(app / "src/crm/mod.rs", public_export)

    route = route_import + "\n" + route_file.read_text()
    route = replace_once(route, "pub fn routes", handler + "\npub fn routes")
    route = replace_once(route, '    route.get("/crm-status", status);\n',
                         '    route.get("/crm-status", status);\n    ' + registration)
    route_file.write_text(route)

    verify = section(lesson, "Verify it")
    input_test, route_test = blocks(verify, "rust")
    input_file = app / "tests/deal_stage_input.rs"
    input_file.write_text(input_test)
    append(app / "tests/api.rs", route_test)
    input_command, api_command = blocks(verify, "bash")[0].splitlines()
    assert "1 passed" in run(input_command.split(), app)
    assert "3 passed" in run(api_command.split(), app)

    exercise = section(lesson, "Try it")
    starter, = blocks(exercise, "rust", indent="   ")
    fix, = blocks(exercise, "rust")
    append(input_file, starter)
    output = run(input_command.split(), app, status=101)
    assert "1 passed; 1 failed" in output and 'UnknownDealStage("")' in output
    print("CSV starter failed on the supplied empty string")

    before_parse = "    let stage = optional_stage(cell)?;"
    fixed = replace_once(starter, before_parse, "    " + fix.rstrip() + "\n" + before_parse)
    input_file.write_text(input_test + "\n" + fixed)
    assert "2 passed" in run(input_command.split(), app)

    swallowed = replace_once(fixed, "optional_stage(cell)?", "optional_stage(cell).unwrap_or(None)")
    input_file.write_text(input_test + "\n" + swallowed)
    output = run(input_command.split(), app, status=101)
    assert "1 passed; 1 failed" in output and 'stage_from_csv(Some("wno")).is_err()' in output
    print("CSV test also failed when the helper hid a typo by applying the default")
    input_file.write_text(input_test + "\n" + fixed)
    return parser_file, route_file, input_test, route_test


def compare(app, reference, parser_file, route_file, input_test, route_test):
    old_parser = run(["git", "show", "chapter-05:src/crm/deal_stage.rs"], reference)
    old_parser_test = old_parser.split("mod parsing_tests {\n")[1].rsplit("\n}", 1)[0]
    old_parser_test = textwrap.dedent(old_parser_test).replace("use super::*;", "use app::crm::*;")
    old_api = run(["git", "show", "chapter-05:tests/api.rs"], reference)
    old_route_test = "#[laravel::test]\n" + old_api.rsplit("\n#[laravel::test]\n", 1)[1]
    prelude = "use laravel::testing::prelude::*;\n"
    test_file = app / "tests/chapter_05_comparison.rs"
    test_file.write_text(
        "mod original {\n" + textwrap.indent(prelude + old_parser_test + "\n" + old_route_test, "    ")
        + "\n}\n\nmod revised {\n"
        + textwrap.indent(prelude + input_test.replace("DealStage, UnknownDealStage,", "DealStage,")
                          + "\n" + route_test, "    ") + "\n}\n"
    )
    command = ["cargo", "test", "--locked", "--test", "chapter_05_comparison"]
    assert "4 passed" in run(command, app)

    original_parser, original_route = parser_file.read_text(), route_file.read_text()
    trials = [
        ("missing input returns an error", parser_file, "None => Ok(None),",
         "None => Err(UnknownDealStage(String::new())),", True),
        ("ready is accepted", parser_file, '"prospect" => Ok(Self::Prospect),',
         '"prospect" | "ready" => Ok(Self::Prospect),', True),
        ("won is parsed as lost", parser_file, '"won" => Ok(Self::Won),',
         '"won" => Ok(Self::Lost),', True),
        ("unknown lookup returns 400", route_file, "laravel::abort(404)", "laravel::abort(400)", True),
        ("qualified is rejected", parser_file, '            "qualified" => Ok(Self::Qualified),\n',
         "", False),
        ("empty text is treated as absent", parser_file, "        Some(text) =>",
         '        Some("") => Ok(None),\n        Some(text) =>', False),
        ("prospect is marked closed", route_file, "stage.is_closed()",
         "stage.is_closed() || stage == DealStage::Prospect", False),
    ]
    for label, path, before, after, old_catches in trials:
        source = path.read_text()
        path.write_text(replace_once(source, before, after))
        for suite, catches in (("original", old_catches), ("revised", True)):
            result = run(command + [suite + "::"], app, status=101 if catches else 0)
            assert "running 2 tests" in result
            assert ("test result: FAILED" if catches else "2 passed") in result
        path.write_text(source)
        print(f"{label}: original {'caught' if old_catches else 'missed'}, revised caught")
    assert parser_file.read_text() == original_parser and route_file.read_text() == original_route
    test_file.unlink()
    print("Seeded parser and HTTP faults detected: 4/7 → 7/7")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--project", type=Path, required=True, help="Completed Chapter 2 app")
    cli.add_argument("--reference", type=Path, required=True, help="CRM repository with chapter-05 tag")
    args = cli.parse_args()

    lesson = (ROOT / LESSON).read_text()
    old = run(["git", "show", f"{BASELINE}:{LESSON}"], ROOT)
    counts = [
        sum(len(re.findall(r"^[ \t]*```rust$", section(text, heading), flags=re.M))
            for heading in ("Build it", "Verify it"))
        for text in (old, lesson)
    ]
    assert counts == [1, 7]
    print(run(["rustc", "--version"], args.project).strip())
    print(f"Rust code blocks in Build it and Verify it: {counts[0]} → {counts[1]}")

    with tempfile.TemporaryDirectory(prefix="harbour-chapter-05-") as tmp:
        app = Path(tmp) / "working-app"
        prepare_project(args.project, app)
        results = check_walkthrough(app, lesson)
        compare(app, args.reference, *results)
        output = run(["cargo", "test", "--locked"], app)
        summaries = re.findall(r"test result: ok\. (\d+) passed; 0 failed", output)
        assert sum(map(int, summaries)) == 9, output
        print("Final Cargo suite: 9 tests passed")


if __name__ == "__main__":
    main()
