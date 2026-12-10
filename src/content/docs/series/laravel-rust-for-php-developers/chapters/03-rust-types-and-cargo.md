---
title: "03 · Rust types and Cargo"
description: "Model a CRM deal stage, test all four outcomes and let the Rust compiler guide your first change."
series: "laravel-rust-for-php-developers"
---

## Introduction

On Monday morning, Harbour’s sales team opens its follow-up list. A qualified deal belongs on it. A won or lost deal is already closed. If a typo such as `"qualifed"` slips into the app, how will the code know where that deal belongs?

In Chapter 2 you wrote a struct with two named fields. Its `online` field took a `bool`, so the compiler rejected `"yes"`. This chapter uses the same idea for a business rule. A deal’s stage will have four possible values, and you’ll see what happens when the team asks for a fifth.

## What you’ll build

You’ll add a `DealStage` type to Harbour CRM and write a test that checks the label and closed flag for each stage.

Work in the app you created with the Laravel CLI in [Chapter 2](/series/laravel-rust-for-php-developers/chapters/02-quick-start/). Open a terminal in the directory that contains `Cargo.toml`. The development server can stay stopped for this chapter.

## From Laravel PHP

If you’ve used a backed enum on an Eloquent model, think of `DealStage::Qualified` as the case you work with in code and `"qualified"` as the string you might store or send. Here we’ll keep the two connected with one method, `as_str()`. Later, the database and React board will use the same four stages.

| Stage in Rust | Text used outside Rust | Closed? |
| --- | --- | --- |
| `DealStage::Prospect` | `prospect` | No |
| `DealStage::Qualified` | `qualified` | No |
| `DealStage::Won` | `won` | Yes |
| `DealStage::Lost` | `lost` | Yes |

A struct holds several named fields at once, like the status response you built in Chapter 2. An enum value represents one of its listed variants at a time. When we add a deal model later, its name and stage will be fields on a struct, and the stage field will have the type `DealStage`. [The Rust Book on structs](https://doc.rust-lang.org/book/ch05-01-defining-structs.html) · [The Rust Book on enums](https://doc.rust-lang.org/book/ch06-01-defining-an-enum.html)

## Build it

### 1. Write the stage type

Create the folder `src/crm` and save this as `src/crm/deal_stage.rs`.

```rust
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum DealStage {
    Prospect,
    Qualified,
    Won,
    Lost,
}

impl DealStage {
    pub fn as_str(self) -> &'static str {
        match self {
            Self::Prospect => "prospect",
            Self::Qualified => "qualified",
            Self::Won => "won",
            Self::Lost => "lost",
        }
    }

    pub fn is_closed(self) -> bool {
        matches!(self, Self::Won | Self::Lost)
    }
}
```

Read `pub fn as_str(self) -> &'static str` from left to right. It’s a public method that takes a stage and returns a reference to text baked into the program. All four strings are literals and are available for the life of the program. In the method body, Rust tries each `match` arm until one fits. The final expression has no semicolon, so its value becomes the method’s return value. [The Rust Book on match](https://doc.rust-lang.org/book/ch06-02-match.html)

`matches!` answers a yes-or-no question. Is this stage Won or Lost? The `|` reads as “or”. The line above `enum` asks Rust to generate common behaviour. `Copy` lets the two methods take the same stage by value because these variants carry no data. `Debug` and the equality derives let us print and compare stages. You’ll see what changes for a `String` in Chapter 4.

### 2. Let the rest of the app use it

Create `src/crm/mod.rs` next to `deal_stage.rs` and put these two lines in it.

```rust
mod deal_stage;

pub use deal_stage::DealStage;
```

Add this line at the end of `src/lib.rs`, keeping all the existing lines.

```rust
pub mod crm;
```

Follow the path `app::crm::DealStage`. `app` is the library name in `Cargo.toml`. `crm` is the module now declared in `src/lib.rs`. Inside it, `mod deal_stage;` brings in the code from `deal_stage.rs`, and `pub use` makes the type available directly under `crm`. Think of that path as the name you import, much like a PHP namespace and class name. [The Rust Book on modules in separate files](https://doc.rust-lang.org/book/ch07-05-separating-modules-into-different-files.html)

Run this from the project root.

```bash
cargo check --locked
```

A successful check ends with a `Finished` line. Cargo uses `Cargo.toml` for the package’s settings and dependency requirements, and `Cargo.lock` for the actual versions selected. That’s the same split you know from `composer.json` and `composer.lock`. `--locked` makes Cargo stop if it would need to change the lockfile. `cargo check` asks whether the code type-checks without building the final executable. The next command runs a test to check the business rule. [The Cargo Book on the manifest and lockfile](https://doc.rust-lang.org/cargo/guide/cargo-toml-vs-cargo-lock.html) · [Cargo check reference](https://doc.rust-lang.org/cargo/commands/cargo-check.html)

## Verify it

Create `tests/deal_stage.rs` in the existing `tests` directory. The test imports `DealStage` through the same public path a caller would use and checks both rules in the table for every stage.

```rust
use app::crm::DealStage;

#[test]
fn stage_names_and_terminal_states_are_explicit() {
    let cases = [
        (DealStage::Prospect, "prospect", false),
        (DealStage::Qualified, "qualified", false),
        (DealStage::Won, "won", true),
        (DealStage::Lost, "lost", true),
    ];

    for (stage, label, closed) in cases {
        assert_eq!(stage.as_str(), label, "wrong label for {stage:?}");
        assert_eq!(stage.is_closed(), closed, "wrong closed flag for {stage:?}");
    }
}
```

Each row is a tuple, a fixed group of values whose positions mean stage, label and closed flag. The loop takes one row at a time and gives its three values those names. If an assertion fails, `{stage:?}` prints the stage that failed.

```bash
cargo test --locked --test deal_stage
cargo test --locked --test api
```

Expect one passing stage test and two passing API tests. If the stage test reports an unresolved import, check the `pub mod crm;` and `pub use` lines. If Cargo says there’s no test target named `deal_stage`, check that the file you created is under `tests/`.

## Try it

The sales team wants an **On hold** column for deals waiting on a reply. An on-hold deal should appear as `on_hold` in the app’s data and still count as open. You’ll add the case and find out which part of that rule the compiler checks for you.

1. In `src/crm/deal_stage.rs`, add `OnHold,` directly after `Qualified,` in the enum. Leave both methods as they are.
2. Run `cargo check --locked`. Find `E0004` and the line it points to. Which method needs your attention?
3. Fix the method so the new stage returns `"on_hold"`. Add a row for it to `tests/deal_stage.rs` with an expected closed flag of `false`. Run `cargo test --locked --test deal_stage` again. You’re done when it passes.

<details>
<summary>Check your answer</summary>

The compiler points to the `match` in `as_str`. It needs an answer for every possible stage. Add this arm to that match.

```rust
Self::OnHold => "on_hold",
```

`is_closed()` already returns `false` for any stage other than Won or Lost. Add the following row to `cases` to check that the new stage stays open.

```rust
(DealStage::OnHold, "on_hold", false),
```

The compiler can tell you a match is missing an arm. The test can tell you your spelling or business rule is wrong. [Rust error E0004](https://doc.rust-lang.org/error_codes/E0004.html)

</details>

After the test passes, remove the variant, the matching arm and the test row. The course uses four stages from here on. Run `cargo test --locked --test deal_stage` once more to check that you’re back to the four-stage version.

## Checkpoint

You now have a type the rest of Harbour CRM can import, a test that covers all four labels and closed flags, and your original API route. The GitHub checkpoint shows the same enum and module layout with its original unit test. Your follow-along test lives in `tests/deal_stage.rs` and checks the type from outside the library. [Browse chapter-03](https://github.com/dalehurley/laravel-rust-crm/tree/v0.3.0-chapter-03) · [Compare with chapter 02](https://github.com/dalehurley/laravel-rust-crm/compare/v0.3.0-chapter-02...v0.3.0-chapter-03)

The stage is a small value Rust can copy. A contact name owns text, so it gives us a reason to learn what copying, moving and borrowing mean. [Continue to Chapter 4 · Ownership and borrowing](/series/laravel-rust-for-php-developers/chapters/04-ownership-and-borrowing/)
