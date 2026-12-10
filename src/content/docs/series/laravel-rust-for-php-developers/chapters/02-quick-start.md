---
title: "02 · Quick start"
description: "Install the Laravel CLI, create your own Laravel Rust app with SQLite and write a typed JSON status endpoint."
series: "laravel-rust-for-php-developers"
---

## Introduction

In Chapter 1, Harbour CRM’s contact feed gave us a request to follow. This time you’ll write the route that answers one. It’s a small endpoint that returns the app’s name and a Boolean. Once you can see the response and test it, you have a working app to build on.

We’ll install Laravel’s CLI, generate your own app and check its version route. Then you’ll write the new endpoint. That order makes it easier to tell whether a problem comes from setup or from the code you just wrote.

## What you’ll build

Create Harbour CRM with the Laravel CLI, run it locally with SQLite and add `GET /api/crm-status`. When you finish, the starter’s health and version routes will still work and the new endpoint will return `{"application":"Harbour CRM","online":true}`. You’ll add an HTTP test for that response.

## From Laravel PHP

Think of the tools you reach for after cloning a PHP app. Composer resolves dependencies, Artisan runs app commands, and you start a server to make your first request. Here, Cargo reads `Cargo.toml` and the lockfile, builds the Rust app and runs it. The new Laravel CLI creates your project and forwards commands such as `laravel migrate` to the compiled app. `laravel dev` runs the local development processes. You’ll use Cargo directly when you check or test your Rust code. [Laravel Rust installation and development](https://laravel.com/rust/docs)

The CLI also installs the starter’s frontend dependencies. Vite runs during development, as it does in a Laravel PHP app using Vite.

## Build it

### 1. Install the new Laravel CLI

Use a POSIX shell on macOS or Linux, or open a WSL shell on Windows. Have [Rust through rustup](https://rustup.rs/), Node 24.11 or later in the Node 24 series, and Git available before you generate the app. If Rust needs a system linker, install your distribution’s C build tools or the Xcode Command Line Tools on macOS.

Install the CLI from Laravel and open a new terminal.

```sh
curl -fsSL https://laravel.com/install.sh | sh
```

```sh
laravel --version
```

Look for output starting with `Laravel CLI`. This edition was checked with `Laravel CLI 0.5.2` and the v0.3.0 Rust starter. If you see `Laravel Installer`, your shell found the older Herd or Composer command first. Run `export PATH="$HOME/.laravel/bin:$PATH"` in your terminal and check the version again. [Laravel CLI 0.5.2 release](https://github.com/laravel/cli-releases/releases/tag/v0.5.2) · [Laravel CLI installation and PATH setup](https://laravel.com/rust/docs#installing-the-laravel-cli)

### 2. Generate your own app

Run this from the folder where you keep your projects.

```sh
laravel new laravel-rust-crm --rust
cd laravel-rust-crm
```

You now have a Laravel Rust app with React, Inertia and TypeScript. The CLI creates `.env`, generates your app key, installs the frontend dependencies and compiles the starter. Keep the generated key in `.env`. You’ll make all the course edits inside this project.

### 3. Set up SQLite for the course

The generated app defaults to PostgreSQL. We’ll use a local SQLite file so everyone can follow the same exercises with one database. In `Cargo.toml`, find the `laravel-rust` entry under `[dependencies]` and set the framework version and database feature.

```toml
laravel-rust = { version = "=0.3.0", features = ["database-sqlite"] }
```

Create `rust-toolchain.toml` next to `Cargo.toml` to select the Rust toolchain used in the course. Run `rustc --version` in the project and check for `rustc 1.99.0`. Rustup may download it the first time.

```toml
[toolchain]
channel = "1.99.0"
components = ["rustfmt", "clippy"]
profile = "minimal"
```

Find and change these three settings in both `.env` and `.env.example`. Leave the other settings in place. Commit only the example configuration if you track your own app in Git.

```dotenv
APP_NAME="Harbour CRM"
DB_CONNECTION=sqlite
DATABASE_URL=sqlite://storage/app/database.sqlite?mode=rwc
```

In `src/config/database.rs`, remove `ConnectionConfig` from the imports and let the `database` function return the configuration from the environment. This removes the generated PostgreSQL connection.

```rust
use laravel::config::database::Database;
use laravel::config::{self, Env};

#[config::section]
fn database(env: &Env) -> Database {
    Database::from_env(env)
}
```

Add these entries to `.gitignore` so your local database and any test environment file stay out of Git.

```gitignore
/storage/app/*.sqlite*
.env.testing
```

Create the database directory, run the starter migrations and launch the development processes from your project root.

```sh
mkdir -p storage/app
laravel migrate
laravel dev
```

The migration command builds the app with the SQLite feature and refreshes its Cargo lockfile. The SQLite URL creates the database file on first connection. `laravel dev` starts the web server, queue worker and Vite. Leave it running and visit [the starter page](http://127.0.0.1:8000) once the server is ready. [Laravel Rust database setup and development commands](https://laravel.com/rust/docs#databases-and-migrations)

In a second terminal, check the existing routes.

```sh
curl -fsS -o /dev/null -w 'Health HTTP %{http_code}\n' http://127.0.0.1:8000/up
curl -fsS -w '\n' http://127.0.0.1:8000/api/version
```

Expect `Health HTTP 200` and `{"laravel":"0.3.0"}`. If a check fails, fix it while you still have the generated route to test.

### 4. Write your status route

Open `src/routes/api.rs`. You’ll see the version route you just called. Add `use serde::Serialize;` alongside the existing imports. Above the `routes` function, write the response type and handler.

```rust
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
```

Inside the existing `routes` function, add `route.get("/crm-status", status);` above the version route. The app mounts this group under `/api`, so the full URL ends in `/api/crm-status`.

`CrmStatus` describes the response data. The derive tells Serde how to serialise it, and `Json` turns it into an HTTP response. The `&'static str` field can hold a literal such as `"Harbour CRM"`. You’ll work with owned text when you get to contact names. [Pinned routing guide](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/routing.md)

## Verify it

Save the route and wait for `laravel dev` to recompile and restart the web server. In the second terminal, ask for your route.

```sh
curl -fsS -w '\nHTTP %{http_code}\n' http://127.0.0.1:8000/api/crm-status
```

```text
{"application":"Harbour CRM","online":true}
HTTP 200
```

The handler supplies the fixed `true` value. The response serialises this Boolean as JSON `true`.

Stop the development processes with **Ctrl+C**. Open `src/testing.rs` and add these two entries inside the existing `.with_envs([...])` array. This gives the tests an in-memory SQLite database.

```rust
("DB_CONNECTION", "sqlite"),
("DATABASE_URL", "sqlite::memory:"),
```

Now open `tests/api.rs`. Keep the generated version test and add your test below it. The file already imports the test prelude.

```rust
#[laravel::test]
async fn the_crm_reports_its_status(app: Application) {
    app.get("/api/crm-status")
        .await
        .assert_ok()
        .assert_json(json!({ "application": "Harbour CRM", "online": true }));
}
```

Run `cargo test --locked --test api` from your project root. Expect two passing tests. The test application makes its own requests, so you can leave the development server stopped.

### If you get stuck

| What you see | What to check |
| --- | --- |
| `laravel --version` starts with `Laravel Installer` | Check the PATH instructions in step 1 and verify that the new CLI comes first. |
| The server tries to connect to PostgreSQL | Check the `database-sqlite` feature, the settings in your actual `.env` and the database config function. Run `laravel migrate` again. |
| The version route works but the status route gives 404 | Request `/api/crm-status`, check the registration in `src/routes/api.rs` and wait for the server to restart. |
| The browser reports a missing Vite manifest | Start the app with `laravel dev` from the project root and wait for Vite to be ready. |

## Try it

In `status()`, change `online: true` to `online: "yes"`. Predict what Cargo will report, then run `cargo check --locked` from the repository root.

<details>
<summary>Check your answer</summary>

Rust reports `E0308` because the field expects `bool` and the value is a string slice. Restore `true` and run `cargo test --locked --test api` again. You’ve now seen the compiler check a field type and the HTTP test check the resulting response. [Rust error E0308](https://doc.rust-lang.org/error_codes/E0308.html)

</details>

## Checkpoint

You have your own app, a route you wrote and two passing HTTP tests. Keep working in this directory. Use the GitHub checkpoint to compare your code if you get stuck. In Chapter 3 you’ll keep this route and use the same toolchain to model four stages of a deal.

[Continue to Chapter 3 · Rust types and Cargo](/series/laravel-rust-for-php-developers/chapters/03-rust-types-and-cargo/)

[Browse chapter-02 on GitHub](https://github.com/dalehurley/laravel-rust-crm/tree/v0.3.0-chapter-02) · [Compare chapter-01 with chapter-02](https://github.com/dalehurley/laravel-rust-crm/compare/v0.3.0-chapter-01...v0.3.0-chapter-02)
