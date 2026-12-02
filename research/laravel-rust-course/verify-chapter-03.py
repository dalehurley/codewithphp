"""Run the printed Chapter 3 steps and compare regression coverage.

Run from the site checkout with the course Rust toolchain on PATH.
Pass a finished Chapter 2 project and a Git checkout of the CRM reference.
The script edits only a temporary copy of the project.
"""

import argparse
import re
import shutil
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CHAPTER = Path(
    "src/content/docs/series/laravel-rust-for-php-developers/chapters/03-rust-types-and-cargo.md"
)
BASELINE = "55532f8cbee179abecdbbbbbb67bc5fde033c9ea"
TEST = "stage_names_and_terminal_states_are_explicit"


def run(args, cwd, expected_exit=0):
    result = subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    if result.returncode != expected_exit:
        raise RuntimeError(
            f"{args} exited {result.returncode}, expected {expected_exit}\n"
            f"{result.stdout}{result.stderr}"
        )
    return result.stdout + result.stderr


def section(text, heading):
    return text.split(f"\n## {heading}\n", 1)[1].split("\n## ", 1)[0]


def blocks(text, language):
    return re.findall(rf"^```{language}\n(.*?)^```$", text, flags=re.M | re.S)


def check_docs(walkthrough, old):
    def rust_edit_count(chapter):
        return sum(
            len(re.findall(r"^[ 	]*```rust$", section(chapter, heading), flags=re.M))
            for heading in ("Build it", "Verify it")
        )

    before, after = map(rust_edit_count, (old, walkthrough))
    assert (before, after) == (1, 4)
    print(f"Rust code blocks in Build it and Verify it: {before} → {after}")


def check_regressions(temp, old_domain, new_test, reference_module):
    crm = temp / "crm"
    crm.mkdir()
    (crm / "mod.rs").write_text(reference_module)
    (temp / "lib.rs").write_text(
        "extern crate self as app;\npub mod crm;\nmod walkthrough {\n" + new_test + "}\n"
    )
    exe = temp / "stage-tests"
    domain = crm / "deal_stage.rs"
    tests = (f"crm::deal_stage::tests::{TEST}", f"walkthrough::{TEST}")
    scores = [0, 0]

    def compare(code):
        domain.write_text(code)
        run(["rustc", "--edition=2024", "--test", "lib.rs", "-o", str(exe)], temp)
        results = []
        for test in tests:
            result = subprocess.run([str(exe), "--exact", test], capture_output=True, text=True)
            if result.returncode not in (0, 101) or "running 1 test" not in result.stdout:
                raise RuntimeError(result.stdout + result.stderr)
            results.append(result.returncode == 101)
        return results

    assert compare(old_domain) == [False, False]
    for variant in ("Prospect", "Qualified", "Won", "Lost"):
        arm = f'Self::{variant} => "{variant.lower()}",'
        method = "matches!(self, Self::Won | Self::Lost)"
        assert old_domain.count(arm) == 1 and old_domain.count(method) == 1
        mutations = {
            "wrong label": old_domain.replace(arm, f'Self::{variant} => "incorrect",', 1),
            "flipped closed flag": old_domain.replace(
                method, f"{method} ^ matches!(self, Self::{variant})", 1
            ),
        }
        for name, mutation in mutations.items():
            caught = compare(mutation)
            scores = [score + hit for score, hit in zip(scores, caught)]
            print(f"{variant:9} {name:20} old={'caught' if caught[0] else 'missed'} new={'caught' if caught[1] else 'missed'}")
    assert scores == [4, 8]
    print(f"Stage-rule regressions caught: {scores[0]}/8 → {scores[1]}/8")


def check_project(project, temp, walkthrough, old_domain, reference_module):
    app = temp / "project"
    shutil.copytree(
        project,
        app,
        ignore=shutil.ignore_patterns(".git", ".env*", "target", "node_modules", "storage"),
    )
    check, = blocks(section(walkthrough, "Build it"), "bash")
    stage_command, api_command = blocks(section(walkthrough, "Verify it"), "bash")[0].splitlines()
    build_type, build_module, declare_module = blocks(section(walkthrough, "Build it"), "rust")
    new_test, = blocks(section(walkthrough, "Verify it"), "rust")
    match_arm, test_row = blocks(section(walkthrough, "Try it"), "rust")
    assert build_type.rstrip() == old_domain.split("#[cfg(test)]")[0].rstrip()
    assert build_module == reference_module
    assert "2 passed" in run(api_command.split(), app)

    crm = app / "src/crm"
    crm.mkdir()
    domain = crm / "deal_stage.rs"
    domain.write_text(build_type)
    (crm / "mod.rs").write_text(build_module)
    lib = app / "src/lib.rs"
    lib.write_text(lib.read_text().rstrip() + "\n\n" + declare_module)
    run(check.split(), app)
    test_file = app / "tests/deal_stage.rs"
    test_file.write_text(new_test)
    assert "1 passed" in run(stage_command.split(), app)
    assert "2 passed" in run(api_command.split(), app)

    temporary_stage = build_type.replace("    Qualified,\n", "    Qualified,\n    OnHold,\n")
    domain.write_text(temporary_stage)
    diagnostic = run(check.split(), app, expected_exit=101)
    assert "error[E0004]" in diagnostic and "DealStage::OnHold" in diagnostic
    print(next(line for line in diagnostic.splitlines() if "E0004" in line))
    domain.write_text(temporary_stage.replace("        match self {\n", f"        match self {{\n            {match_arm.strip()}\n"))
    test_file.write_text(new_test.replace("    let cases = [\n", f"    let cases = [\n        {test_row.strip()}\n"))
    assert "1 passed" in run(stage_command.split(), app)
    domain.write_text(build_type)
    test_file.write_text(new_test)
    assert "1 passed" in run(stage_command.split(), app)
    assert "2 passed" in run(api_command.split(), app)
    print("Follow-along: 2 baseline API tests, check OK, 1 stage and 2 API tests, E0004, stage test fixed, 3 tests after reset")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True, help="Chapter 2 follow-along project")
    parser.add_argument("--reference", type=Path, required=True, help="CRM Git checkout containing chapter-03")
    args = parser.parse_args()

    walkthrough = (ROOT / CHAPTER).read_text()
    before = run(["git", "show", f"{BASELINE}:{CHAPTER}"], ROOT)
    published = "chapter-03:src/crm/"
    old_domain = run(["git", "show", published + "deal_stage.rs"], args.reference)
    reference_module = run(["git", "show", published + "mod.rs"], args.reference)
    new_test, = blocks(section(walkthrough, "Verify it"), "rust")

    print(run(["rustc", "--version"], args.project).strip())
    check_docs(walkthrough, before)
    with tempfile.TemporaryDirectory(prefix="harbour-chapter-03-") as folder:
        temp = Path(folder)
        check_regressions(temp, old_domain, new_test, reference_module)
        check_project(args.project, temp, walkthrough, old_domain, reference_module)


if __name__ == "__main__":
    main()
