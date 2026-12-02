---
title: "02 · Quick start"
description: "Run the pinned Laravel Rust starter with SQLite and build a typed JSON status endpoint."
series: "laravel-rust-for-php-developers"
---

## Introduction

Chapter 1 looked at a familiar Laravel request in a new language. Now you’ll run one yourself. We’ll start from Harbour CRM’s pinned starter, set up its local SQLite database and add a small endpoint that answers with the app’s name and status.

Think of it like the first route you add to a fresh Laravel PHP app. Once it responds, you have a known working setup. That gives you somewhere to try the Rust language examples in the next chapter.

## What you’ll build

Start the skeleton locally and add `GET /api/crm-status`. You will have a working route before learning the ownership and type rules behind it.

## From Laravel PHP

Think of Cargo as the tool that resolves Rust dependencies, builds binaries and runs tests. The local app’s CLI dispatches commands such as `migrate` through the same binary as the web server. The public installer supports `laravel new example-app --rust`. Use the course checkout for the exact dependency versions and SQLite settings in these lessons. [Pinned installation guide](https://github.com/laravel/framework-rust/blob/v0.1.3/docs/installation.md)

## Build it

1. Install Git, [rustup](https://rustup.rs/) and Node 24.11 or newer in the Node 24 line. In a POSIX shell, clone the starter and check the toolchain. On macOS, install Xcode Command Line Tools if you lack a linker. On Linux, use your distribution’s C build tools. On Windows, the shell commands use WSL.

   ```sh
   git clone --branch chapter-01 https://github.com/dalehurley/laravel-rust-crm.git
   cd laravel-rust-crm
   git switch -c my-chapter-02
   rustc --version
   node --version
   ```

2. Start with the checked-in configuration. The examples use SQLite so you can run the web app and worker on one machine. Generate your own application key.

   ```sh
   cp -n .env.example .env
   mkdir -p storage/app
   npm ci
   npm run build
   cargo run --locked -- key:generate
   cargo run --locked -- migrate
   cargo run --locked
   ```

3. In `src/routes/api.rs`, add the response type and handler below. Add `route.get("/crm-status", status);` inside `routes`. The API route group already supplies the `/api` prefix. Restart the server after compiling the change.

   ```rust
   use serde::Serialize;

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

   `&'static str` suits a string literal. Later, user-supplied text will use `String` when the application needs to own it.

## Verify it

In a second terminal, run `curl --fail http://localhost:8000/up` and `curl --fail http://localhost:8000/api/crm-status`. The first should succeed and the second should return the object `{"application":"Harbour CRM","online":true}`. Add the chapter’s HTTP assertion in `tests/api.rs` and run `cargo test --locked --test api`.

If compilation succeeds and the browser reports a missing Vite manifest, run `npm run build` in the same checkout. If `/crm-status` returns 404, include the API group’s prefix.

## Try it

**Exercise.** Change `online: true` to `online: "yes"` and run `cargo check --locked`.

**Answer.** The field expects a Boolean, so the compiler rejects the assignment. Restore `true` and rerun the HTTP test to confirm the wire contract.

## Checkpoint

[Browse chapter-02 on GitHub](https://github.com/dalehurley/laravel-rust-crm/tree/chapter-02). [Compare with chapter 01](https://github.com/dalehurley/laravel-rust-crm/compare/chapter-01...chapter-02).

Next chapter: [03 · Rust types and Cargo](/series/laravel-rust-for-php-developers/chapters/03-rust-types-and-cargo/).
