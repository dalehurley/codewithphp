---
title: "05 · Errors, traits and async"
description: "Model optional and invalid data explicitly, implement FromStr and use the result in a Laravel Rust handler."
series: "laravel-rust-for-php-developers"
---

## Introduction

The deal enum can represent four valid states, but a URL can contain any text. If someone asks Harbour CRM about a stage it has never heard of, the handler needs to recognise the bad input and respond appropriately. There’s also a difference between leaving an optional field out and entering an invalid value.

You’ll express those cases with Rust’s `Option` and `Result`, then connect the parser to a route. This gives you a small example of handling errors inside an async Laravel Rust handler before the app starts querying the database.

## What you’ll build

Expose the meaning of a deal stage at `GET /api/deal-stages/{stage}`. A known stage returns JSON and an unknown stage returns 404.

## From Laravel PHP

Compare a nullable return with `Option<T>`, and a fallible operation with `Result<T, E>`. A trait is a typed contract that can expose behaviour across different types. PHP exceptions can cross several call frames, while Rust’s `?` propagates the error through each compatible `Result` return. An `async fn` builds a future. At a database call you will use `.await?` to wait without blocking the worker thread while I/O is pending, then propagate any error. [Rust Book on error handling](https://doc.rust-lang.org/book/ch09-00-error-handling.html) · [Rust Book on async](https://doc.rust-lang.org/book/ch17-00-async-await.html)

## Build it

1. In `src/crm/deal_stage.rs`, declare `UnknownDealStage(String)` and derive `thiserror::Error`. Implement `std::str::FromStr` for `DealStage` by matching the same four strings from chapter 03 and returning an error for an unfamiliar value.
2. Add this helper to practise the distinction between blank and invalid input. `map` attempts parsing only when a string is present. `transpose` makes the error available on the outer return type.

   ```rust
   pub fn optional_stage(value: Option<&str>) -> Result<Option<DealStage>, UnknownDealStage> {
       value.map(str::parse).transpose()
   }
   ```

3. Register `/deal-stages/{stage}` in `src/routes/api.rs`. Receive `Params(stage): Params<String>`, use `stage.parse::<DealStage>()`, map the error to `laravel::abort(404)` and return `Json` with `stage.as_str()` and `stage.is_closed()`. The handler is async because that is the routing contract. The short parse itself is synchronous. [Pinned routing guide](https://github.com/laravel/framework-rust/blob/v0.1.3/docs/routing.md)

## Verify it

Run `cargo test --locked`. The unit test distinguishes `None`, `Some("won")` and `Some("ready")`. The HTTP test asserts that `/api/deal-stages/won` succeeds with `closed: true`, and `/api/deal-stages/ready` returns 404.

## Try it

**Exercise.** A later CSV importer has an optional stage column. What should happen when a row contains an omitted stage versus a misspelling?

**Answer.** Treat absence as `Ok(None)` so the importer can deliberately choose a default. Return `Err` on a misspelling so the operator can correct the source row.

## Checkpoint

[Browse chapter-05 on GitHub](https://github.com/dalehurley/laravel-rust-crm/tree/chapter-05). [Compare with chapter 04](https://github.com/dalehurley/laravel-rust-crm/compare/chapter-04...chapter-05).

Next chapter: [06 · Workspaces and migrations](/series/laravel-rust-for-php-developers/chapters/06-workspaces-and-migrations/).
