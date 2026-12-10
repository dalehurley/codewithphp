"""Replay Chapter 4 from a completed Chapter 2 project using the course Rust toolchain."""

import argparse
import re
import shutil
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CHAPTERS = Path("src/content/docs/series/laravel-rust-for-php-developers/chapters")
LESSON = CHAPTERS / "04-ownership-and-borrowing.md"
BASELINE = "747550f92830a926108667f52c9b05779b403601"
TEST = "reads_trims_and_returns_the_owned_name"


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
    return [
        "".join(line.removeprefix(indent) for line in code.splitlines(keepends=True))
        for code in re.findall(pattern, text, flags=re.M | re.S)
    ]


def check_regressions(temp, original, new_test):
    assert new_test.startswith("use app::crm::ContactName;")
    probe = temp / "probe.rs"
    executable = temp / "name-tests"

    def catches(source, original_fails):
        probe.write_text(
            "extern crate self as app;\npub mod crm {\n" + source + "}\n" + new_test
        )
        run(["rustc", "--edition=2024", "--test", str(probe), "-o", str(executable)], temp)
        for name, status in (
            ("crm::tests::a_name_can_be_read_then_edited_then_moved", original_fails),
            (TEST, original_fails is not None),
        ):
            output = run([str(executable), "--exact", name], temp, status=101 if status else 0)
            assert "running 1 test" in output
            assert not status or "assertion `left == right` failed" in output

    catches(original, None)
    # Each trial changes one operation in the same reference implementation.
    mutations = [
        ("Construction trims too early", "Self(name)", "Self(name.trim().to_owned())", True),
        ("Reading hides untrimmed text", "self.0.as_str()", "self.0.trim()", True),
        ("Trimming leaves trailing space", "self.0.trim().to_owned()", "self.0.trim_start().to_owned()", True),
        ("Trimming ignores tabs and newlines", "self.0.trim().to_owned()", "self.0.trim_matches(' ').to_owned()", False),
        ("Trimming collapses internal spaces", "self.0.trim().to_owned()", 'self.0.split_whitespace().collect::<Vec<_>>().join(" ")', False),
    ]
    for description, old, new, original_fails in mutations:
        assert original.count(old) == 1
        catches(original.replace(old, new, 1), original_fails)
        print(f"{description}: original {'caught' if original_fails else 'missed'}, revised caught")
    print("Seeded normalisation errors detected: 3/5 → 5/5")


def check_walkthrough(temp, project, lesson, original, original_module):
    app = temp / "working-app"
    shutil.copytree(
        project, app,
        ignore=shutil.ignore_patterns(".git", ".env*", "target", "node_modules", "storage"),
    )
    chapter3 = (ROOT / CHAPTERS / "03-rust-types-and-cargo.md").read_text()
    stage, crm_module, crm_export = blocks(section(chapter3, "Build it"), "rust")
    stage_test, = blocks(section(chapter3, "Verify it"), "rust")

    crm = app / "src/crm"
    crm.mkdir()
    (crm / "deal_stage.rs").write_text(stage)
    (crm / "mod.rs").write_text(crm_module)
    lib = app / "src/lib.rs"
    lib.write_text(lib.read_text().rstrip() + "\n\n" + crm_export)
    (app / "tests/deal_stage.rs").write_text(stage_test)

    name_impl, name_module = blocks(section(lesson, "Build it"), "rust")
    assert name_impl.rstrip() == original.split("#[cfg(test)]")[0].rstrip()
    assert crm_module + "\n" + name_module == original_module
    (crm / "contact_name.rs").write_text(name_impl)
    (crm / "mod.rs").write_text(crm_module + "\n" + name_module)

    verify = section(lesson, "Verify it")
    new_test, = blocks(verify, "rust")
    cargo_test, = blocks(verify, "bash")
    command = cargo_test.split()
    destination = app / "tests/contact_name.rs"
    destination.write_text(new_test)
    assert "1 passed" in run(command, app)

    anchor = "        assert_eq!(saved, expected);"
    added, = re.findall(r"add `(assert_eq!.*?;)` just below", verify)
    assert new_test.count(anchor) == 1
    destination.write_text(new_test.replace(anchor, f"{anchor}\n        {added}"))
    diagnostic = run(command, app, status=101)
    assert "error[E0382]" in diagnostic and added in diagnostic
    print(next(line for line in diagnostic.splitlines() if "E0382" in line))
    destination.write_text(new_test)
    assert "1 passed" in run(command, app)

    exercise = section(lesson, "Try it")
    preview, = blocks(exercise, "rust", indent="   ")
    answer, = blocks(exercise, "rust")
    destination.write_text(new_test + "\n" + preview)
    diagnostic = run(command, app, status=101)
    assert "error[E0502]" in diagnostic and "name.trim_in_place();" in diagnostic
    print(next(line for line in diagnostic.splitlines() if "E0502" in line))

    use = '    assert_eq!(original, "  Ada Nguyen  ");\n'
    trim = "    name.trim_in_place();\n"
    early_use = preview.replace(use, "").replace(trim, use + trim)
    destination.write_text(new_test + "\n" + early_use)
    assert "2 passed" in run(command, app)

    borrowed = "let original = name.as_str();"
    assert preview.count(borrowed) == 1
    destination.write_text(new_test + "\n" + preview.replace(borrowed, answer.strip()))
    assert "2 passed" in run(command, app)
    for target, count in (("api", 2), ("deal_stage", 1), ("contact_name", 2)):
        assert f"{count} passed" in run(["cargo", "test", "--locked", "--test", target], app)
    print("Course app: 2 API tests, 1 deal-stage test and 2 contact-name tests passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True, help="Chapter 2 follow-along project")
    parser.add_argument("--reference", type=Path, required=True, help="CRM Git checkout containing chapter-04")
    args = parser.parse_args()

    old = run(["git", "show", f"{BASELINE}:{LESSON}"], ROOT)
    lesson = (ROOT / LESSON).read_text()
    original = run(["git", "show", "chapter-04:src/crm/contact_name.rs"], args.reference)
    original_module = run(["git", "show", "chapter-04:src/crm/mod.rs"], args.reference)
    print(run(["rustc", "--version"], args.project).strip())

    counts = [
        sum(len(re.findall(r"^[ \t]*```rust$", section(text, heading), flags=re.M))
            for heading in ("Build it", "Verify it"))
        for text in (old, lesson)
    ]
    assert counts == [1, 3]
    print(f"Rust code blocks in Build it and Verify it: {counts[0]} → {counts[1]}")
    new_test, = blocks(section(lesson, "Verify it"), "rust")
    with tempfile.TemporaryDirectory(prefix="harbour-chapter-04-") as folder:
        temp = Path(folder)
        check_regressions(temp, original, new_test)
        check_walkthrough(temp, args.project, lesson, original, original_module)


if __name__ == "__main__":
    main()
