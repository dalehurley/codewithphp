---
title: "03 · Rust types and Cargo"
description: "Translate PHP enums and typed data into Rust structs, modules and exhaustive matches."
series: "laravel-rust-for-php-developers"
---

## Introduction

Your first route returned a struct with a name and a Boolean. Harbour CRM will also need to represent choices, such as whether a deal is a prospect, qualified, won or lost. If you’ve used a backed enum in an Eloquent model, you already know why a fixed set of states helps.

You’ll turn those four states into a reusable Rust type and make it available to the rest of the app. The pipeline stays small enough to test on its own before you store deals in the database.

## What you’ll build

Keep the status route and add a small model of the deal pipeline. It will later be used in the database and React board.

## From Laravel PHP

A Rust `struct` groups named fields much like a small DTO with promoted constructor properties. An `enum` describes a finite set of shapes. Rust checks a `match` for exhaustiveness. Modules and `pub` control what callers can name. Cargo’s manifest declares dependencies and features, and its lockfile records the resolved dependencies. [Rust Book on structs and enums](https://doc.rust-lang.org/book/ch06-00-enums.html)

## Build it

1. Add `pub mod crm;` to `src/lib.rs`. In `src/crm/mod.rs`, declare `mod deal_stage;` and re-export `DealStage` so callers can use `app::crm::DealStage`.
2. Create `src/crm/deal_stage.rs`. Give the enum four variants and derive equality and debug formatting for the test. `Copy` is appropriate here because each variant is a small value with no owned data.

   ```rust
   #[derive(Clone, Copy, Debug, PartialEq, Eq)]
   pub enum DealStage {
       Prospect,
       Qualified,
       Won,
       Lost,
   }
   ```

3. Add an `impl DealStage` block with `as_str(self) -> &'static str` and `is_closed(self) -> bool`. Map each variant to its lowercase spelling with `match`. Use `matches!(self, Self::Won | Self::Lost)` for terminal stages. The final expression in each function returns its value.

## Verify it

Add a test asserting `DealStage::Qualified.as_str() == "qualified"` and that only Won and Lost are terminal. Run `cargo test --locked stage_names_and_terminal_states_are_explicit`. Cargo compiles both the application and the tests, so public callers also must agree on the type.

## Try it

**Exercise.** Add `OnHold` to the enum. What happens when you build?

**Answer.** The exhaustive match in `as_str` needs a new arm. Give it a spelling and explicitly decide whether it is terminal before undoing the exercise. Later, the database and board will need the same decision.

## Checkpoint

[Browse chapter-03 on GitHub](https://github.com/dalehurley/laravel-rust-crm/tree/chapter-03). [Compare with chapter 02](https://github.com/dalehurley/laravel-rust-crm/compare/chapter-02...chapter-03).

Next chapter: [04 · Ownership and borrowing](/series/laravel-rust-for-php-developers/chapters/04-ownership-and-borrowing/).
