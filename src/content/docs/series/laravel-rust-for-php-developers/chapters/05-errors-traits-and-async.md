---
title: "05 · Errors, traits and async"
description: "Turn URL text into a deal stage, return the right HTTP response and practise handling blank CSV cells."
series: "laravel-rust-for-php-developers"
---

## Introduction

A teammate opens `/api/deal-stages/won` to check what Harbour means by a won deal. The response should say `"closed": true`. If they swap `won` for `ready`, there’s no such stage, so they should get a 404.

Chapter 3 defined the valid stages. Follow a request through the conversion, then reuse the parser in a CSV preview where an absent stage and a typo need different outcomes.

## What you’ll build

Add a stage lookup to the Harbour app you’ve been building since Chapter 2. Start from your [Chapter 4 project](/series/laravel-rust-for-php-developers/chapters/04-ownership-and-borrowing/) and open a terminal alongside `Cargo.toml`. The HTTP tests send requests through the app, so the dev server can stay stopped.

## From Laravel PHP

A PHP controller could call `DealStage::tryFrom($stage)` and use `abort(404)` for an unknown stage. In Rust, `Result` carries the converted stage or an error. `Option` describes whether a value was supplied. You decide what each result means at the call site.

| Input to the optional parser | Meaning | Result |
| --- | --- | --- |
| `None` | The caller supplied no value. | `Ok(None)` |
| `Some("won")` | The caller supplied a known stage. | `Ok(Some(DealStage::Won))` |
| `Some("ready")` | The caller supplied text the parser can’t recognise. | `Err(UnknownDealStage)` |

Read `Result<Option<DealStage>, UnknownDealStage>` from the outside in. Did parsing succeed? If so, did the caller supply a stage? An importer can default missing data and still flag a typo. [The Rust Book on Result](https://doc.rust-lang.org/book/ch09-02-recoverable-errors-with-result.html)

## Build it

### 1. Teach the enum to parse text

Open `src/crm/deal_stage.rs`. Keep the enum and methods you wrote in Chapter 3. Add this code at the end of the file.

```rust
#[derive(Debug, thiserror::Error)]
#[error("unknown deal stage: {0}")]
pub struct UnknownDealStage(String);

impl std::str::FromStr for DealStage {
    type Err = UnknownDealStage;

    fn from_str(value: &str) -> Result<Self, Self::Err> {
        match value {
            "prospect" => Ok(Self::Prospect),
            "qualified" => Ok(Self::Qualified),
            "won" => Ok(Self::Won),
            "lost" => Ok(Self::Lost),
            value => Err(UnknownDealStage(value.to_owned())),
        }
    }
}

pub fn optional_stage(value: Option<&str>) -> Result<Option<DealStage>, UnknownDealStage> {
    match value {
        Some(text) => Ok(Some(text.parse()?)),
        None => Ok(None),
    }
}
```

A trait describes behaviour a type promises to provide, much like an interface in PHP. `FromStr` asks for a conversion from `&str` and the type of error that can come back. With that trait implemented, `"won".parse::<DealStage>()` calls your conversion. The error keeps an owned copy of the unrecognised text. The `thiserror` dependency is already in the starter. [Rust FromStr reference](https://doc.rust-lang.org/std/str/trait.FromStr.html)

In the optional parser, the `Some` branch tries to parse the text. The `?` gives you the stage when parsing succeeds and returns early with the error when it fails. An empty string is still text at this layer, so it fails to parse. You’ll make a different choice for blank CSV cells in the exercise.

Append this re-export to `src/crm/mod.rs` so a test can import the type and helper.

```rust
pub use deal_stage::{UnknownDealStage, optional_stage};
```

### 2. Turn the result into an HTTP response

In `src/routes/api.rs`, add this import above the existing imports.

```rust
use crate::crm::DealStage;
```

Add the handler above `pub fn routes`.

```rust
async fn stage(Params(stage): Params<String>) -> laravel::Result<Json<serde_json::Value>> {
    let stage = stage.parse::<DealStage>().map_err(|_| laravel::abort(404))?;
    Ok(Json(json!({ "stage": stage.as_str(), "closed": stage.is_closed() })))
}
```

Add this line inside `routes` and keep the existing registrations. The app already mounts these routes under `/api`.

```rust
route.get("/deal-stages/{stage}", stage);
```

Follow a request for `/api/deal-stages/ready`. `Params` gives the handler the string `"ready"`. The parser returns its own error. `map_err` turns it into the 404 this lookup needs, and `?` returns it before the JSON line. Another caller, such as an importer, can use the parser and make its own decision. [Laravel Rust v0.3.0 routing guide](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/routing.md)

Calling the `async fn` gives the framework a future. Parsing here is synchronous. Later, `.await` on a database query lets the runtime run other ready work while the query is pending. The handler still waits for the result it needs to respond. [The Rust Book on futures and await](https://doc.rust-lang.org/book/ch17-01-futures-and-syntax.html)

## Verify it

Create `tests/deal_stage_input.rs` and write the test below. This is ordinary Rust code with no HTTP request to wait for.

```rust
use app::crm::{DealStage, UnknownDealStage, optional_stage};

#[test]
fn parses_every_stage_and_distinguishes_missing_from_invalid() {
    let known = [
        ("prospect", DealStage::Prospect),
        ("qualified", DealStage::Qualified),
        ("won", DealStage::Won),
        ("lost", DealStage::Lost),
    ];

    for (text, stage) in known {
        assert_eq!(optional_stage(Some(text)).unwrap(), Some(stage));
    }

    assert_eq!(optional_stage(None).unwrap(), None);
    assert!(optional_stage(Some("ready")).is_err());
    assert!(optional_stage(Some("")).is_err());
}
```

Open `tests/api.rs` and append this feature test. Keep the existing tests and the test prelude import.

```rust
#[laravel::test]
async fn stage_lookup_returns_json_or_404(app: Application) {
    let stages = [
        ("prospect", false),
        ("qualified", false),
        ("won", true),
        ("lost", true),
    ];

    for (stage, closed) in stages {
        let path = format!("/api/deal-stages/{stage}");
        app.get(&path)
            .await
            .assert_ok()
            .assert_json(json!({ "stage": stage, "closed": closed }));
    }

    app.get("/api/deal-stages/ready").await.assert_not_found();
}
```

In a Laravel PHP feature test you can make assertions when `$this->getJson(...)` returns. Here `app.get(...).await` gives you the completed response to assert on. The parser test checks the conversion on its own. The HTTP test checks how the app uses it. [Laravel PHP HTTP tests](https://laravel.com/php/docs/12.x/http-tests)

```bash
cargo test --locked --test deal_stage_input
cargo test --locked --test api
```

Expect one passing input test and three passing API tests.

## Try it

In a CSV preview, an absent or whitespace-only stage defaults to Prospect. `" won "` becomes Won. `"wno"` should still be an error so the importer can flag the row.

1. Append this helper and test to `tests/deal_stage_input.rs`. The helper belongs in the test file for this exercise.

   ```rust
   fn stage_from_csv(cell: Option<&str>) -> Result<DealStage, UnknownDealStage> {
       let stage = optional_stage(cell)?;
       Ok(stage.unwrap_or(DealStage::Prospect))
   }

   #[test]
   fn csv_uses_a_default_only_for_missing_or_blank_stages() {
       assert_eq!(stage_from_csv(None).unwrap(), DealStage::Prospect);
       assert_eq!(stage_from_csv(Some("")).unwrap(), DealStage::Prospect);
       assert_eq!(stage_from_csv(Some("   ")).unwrap(), DealStage::Prospect);
       assert_eq!(stage_from_csv(Some(" won ")).unwrap(), DealStage::Won);
       assert!(stage_from_csv(Some("wno")).is_err());
   }
   ```

2. Run `cargo test --locked --test deal_stage_input`. The new test fails on `Some("")`. The parser received an empty string, returned an error, and the helper’s `?` returned before it reached the default.
3. Change only `stage_from_csv`. Trim a supplied cell and turn an empty result into `None` before calling `optional_stage`. Run the command again. You’re done when both tests pass and the typo still returns an error.

<details>
<summary>Check your answer</summary>

Add this as the first line inside `stage_from_csv`.

```rust
let cell = cell.map(str::trim).filter(|text| !text.is_empty());
```

`map` trims a supplied cell and leaves an absent cell alone. `filter` keeps the trimmed text only if it contains something. Now the helper defaults a blank cell, and the `?` still passes a genuine parse error back to the importer.

</details>

## Checkpoint

Keep the parser and HTTP tests. The CSV helper stays in its test file. [Browse chapter-05](https://github.com/dalehurley/laravel-rust-crm/tree/v0.3.0-chapter-05) · [Compare with chapter 04](https://github.com/dalehurley/laravel-rust-crm/compare/v0.3.0-chapter-04...v0.3.0-chapter-05)

The same `.await?` pattern will appear when you run schema changes and read from the database. [Continue to Chapter 6 · Workspaces and migrations](/series/laravel-rust-for-php-developers/chapters/06-workspaces-and-migrations/)
