---
title: "02 · Quick start"
description: "Run the pinned Laravel Rust starter with SQLite and build a typed JSON status endpoint."
series: "laravel-rust-for-php-developers"
---

## Introduction

In Chapter 1, Harbour CRM’s contact feed gave us a request to follow. This time you’ll write the route that answers one. It’s a small endpoint that returns the app’s name and a Boolean. Once you can see the response and test it, you have a working app to build on.

We’ll start by asking the starter which version it’s running. Then we’ll add the new route. That order makes it easier to tell whether a problem comes from setup or from the code you just wrote.

## What you’ll build

Run Harbour CRM locally with SQLite, then add `GET /api/crm-status`. When you finish, the starter’s health and version routes will still work and the new endpoint will return `{"application":"Harbour CRM","online":true}`. You’ll add an HTTP test for that response.

## From Laravel PHP

Think of the tools you reach for after cloning a PHP app. Composer resolves dependencies, Artisan runs app commands, and you start a server to make your first request. Here, Cargo reads `Cargo.toml` and the lockfile, builds the Rust app and runs it. The compiled app handles commands such as `migrate` and starts its HTTP server when you run it without a command. In `cargo run --locked -- migrate`, the standalone `--` hands `migrate` to the app. [Cargo run reference](https://doc.rust-lang.org/cargo/commands/cargo-run.html) · [Pinned Laravel Rust installation guide](https://github.com/laravel/framework-rust/blob/v0.1.3/docs/installation.md)

You’ll also build the starter’s browser assets with npm, just as you might in a Laravel PHP app that uses Vite.

## Build it

### 1. Start from the previous chapter’s tag

Have Git, [rustup](https://rustup.rs/) and Node 24.11 or later in the Node 24 series installed. Use a POSIX shell on macOS or Linux, or run the commands inside WSL on Windows. Install your system’s C build tools if you need a linker. On macOS these come with the Xcode Command Line Tools.

```sh
git clone --branch chapter-01 https://github.com/dalehurley/laravel-rust-crm.git
cd laravel-rust-crm
git switch -c build-chapter-02
rustc --version
node --version
```

Git starts the clone at the published `chapter-01` tag. Your new branch gives you a place to edit it. The checked-in toolchain file selects Rust 1.99.0, so the first `rustc` command may download it. Check for `rustc 1.99.0` before going on.

### 2. Run the starter and check it

From the repository root, copy the example configuration, build the browser assets and prepare the local SQLite database. Generate the app key once for this fresh clone. Keep that key when you return to the same checkout.

```sh
test -f .env || cp .env.example .env
mkdir -p storage/app
npm ci
npm run build
cargo run --locked -- key:generate
cargo run --locked -- migrate
cargo run --locked
```

The first Rust build downloads and compiles dependencies. Once the server prints `http://127.0.0.1:8000`, leave it running in that terminal. You can open the address in your browser to see the starter page. In a second terminal, check the two existing routes.

```sh
curl -fsS -o /dev/null -w 'Health HTTP %{http_code}\n' http://127.0.0.1:8000/up
curl -fsS -w '\n' http://127.0.0.1:8000/api/version
```

Expect `Health HTTP 200` and `{"laravel":"0.1.3"}`. You now have a known working server and an existing JSON route. If either request fails, fix that before changing the code.

### 3. Give the app a status route

Stop the server with **Ctrl+C** in its terminal. Open `src/routes/api.rs` and replace the file with the version below. It keeps the existing version route and registers a second handler.

```rust
use laravel::prelude::*;
use serde::Serialize;
use serde_json::json;

#[derive(Serialize)]
struct CrmStatus {
    application: &'static str,
    online: bool,
}

async fn status() -> Json<CrmStatus> {
    Json(CrmStatus {
        application: "Harbour CRM",
        online: true,
    })
}

pub fn routes(route: &mut Router) {
    route.get("/crm-status", status);
    route.get("/version", async || Json(json!({ "laravel": laravel::VERSION })));
}
```

The app mounts this group under `/api`. That’s why you register `/crm-status` here and request `/api/crm-status` from the browser. `CrmStatus` describes the response data, `#[derive(Serialize)]` lets Serde serialise it, and `Json` turns it into an HTTP response. The `&'static str` field can hold a string literal such as `"Harbour CRM"`. You’ll work with owned text when you get to contact names. [Pinned routing guide](https://github.com/laravel/framework-rust/blob/v0.1.3/docs/routing.md)

## Verify it

Start the server again with `cargo run --locked`. In the second terminal, ask for the new route.

```sh
curl -fsS -w '\nHTTP %{http_code}\n' http://127.0.0.1:8000/api/crm-status
```

```text
{"application":"Harbour CRM","online":true}
HTTP 200
```

The handler supplies the fixed `true` value. Look at how it appears in JSON. Both the Rust field and the HTTP response use a Boolean.

Add this test to the bottom of `tests/api.rs`, below the existing version test. The file already imports the test prelude.

```rust
#[laravel::test]
async fn the_crm_reports_its_status(app: Application) {
    app.get("/api/crm-status")
        .await
        .assert_ok()
        .assert_json(json!({ "application": "Harbour CRM", "online": true }));
}
```

From the repository root, run `cargo test --locked --test api`. Expect two passing tests. One protects the starter’s version route. The other checks your new response. The tests make requests through the test application, so they can run with the server stopped.

### If you get stuck

| What you see | What to check |
| --- | --- |
| `curl` cannot connect | Leave `cargo run --locked` running in the first terminal. Use the address printed by the app. |
| The browser reports a missing Vite manifest | Run `npm ci` and `npm run build` from the same checkout as the server. |
| The version route works but the status route gives 404 | Request `/api/crm-status`, confirm the route is registered, then stop and restart the server to load the edit. |

## Try it

In `status()`, change `online: true` to `online: "yes"`. Predict what Cargo will report, then run `cargo check --locked` from the repository root.

<details>
<summary>Check your answer</summary>

Rust reports `E0308` because the field expects `bool` and the value is a string slice. Restore `true` and run `cargo test --locked --test api` again. You’ve now seen the compiler check a field type and the HTTP test check the resulting response. [Rust error E0308](https://doc.rust-lang.org/error_codes/E0308.html)

</details>

## Checkpoint

You have a working app, a route you wrote and two passing HTTP tests. Compare your two edited files with the Chapter 2 tag. In Chapter 3 you’ll keep this route and use the same toolchain to model the four possible stages of a deal.

[Continue to Chapter 3 · Rust types and Cargo](/series/laravel-rust-for-php-developers/chapters/03-rust-types-and-cargo/)

[Browse chapter-02 on GitHub](https://github.com/dalehurley/laravel-rust-crm/tree/chapter-02) · [Compare chapter-01 with chapter-02](https://github.com/dalehurley/laravel-rust-crm/compare/chapter-01...chapter-02)
