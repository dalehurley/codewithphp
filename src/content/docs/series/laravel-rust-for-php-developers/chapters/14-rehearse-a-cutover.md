---
title: "14 · Rehearse a PHP-to-Rust cutover"
description: "Validate a local release and compare synthetic PHP and Rust exports before planning a traffic cutover."
series: "laravel-rust-for-php-developers"
---

## Introduction

Harbour CRM now has a contact feed and a worker that can produce exports. A local release gives you a way to check how those pieces fit together when the app runs as a compiled binary. Imagine you already have a Laravel PHP app and want to try serving one read-only endpoint from Rust.

You’ll compare sample data, decide which behaviour must match and rehearse how to fall back to PHP. The exercises use local fixtures so you can practise the handover without moving live traffic.

## What you’ll build

Run the release binary locally and rehearse moving the read-only contact feed from a Laravel PHP app. Use the contact-feed example from Chapter 1 to decide what must match and when to return traffic to PHP.

## From Laravel PHP

You still need to verify database changes, migrations, web and worker processes, secrets, assets and health checks. The Rust app adds a compiled binary for the target OS and architecture. This starter uses external frontend build output and view files at runtime. The web and queue processes must run compatible versions during a rollout. [Pinned deployment guide](https://github.com/laravel/framework-rust/blob/v0.1.3/docs/deployment.md)

## Build it

1. With your local fixture database configured and dependencies installed, build the frontend and the release binary. Run the migration from the repository directory and start the compiled app. Stop any development server already using port 8000.

   ```sh
   npm run build
   cargo test --locked
   cargo build --release --locked
   ./target/release/laravel-rust-crm migrate
   ./target/release/laravel-rust-crm
   ```

2. Compare the synthetic PHP CSV and Rust JSON fixtures. The example uses normalised email as the identity key for two fixtures. A real rehearsal needs stable source IDs, association mapping, verified write ownership and a reconciliation procedure.

   ```sh
   python3 exercises/cutover/reconcile.py \
     exercises/cutover/php-contacts.csv \
     exercises/cutover/rust-contacts.json
   ```

3. Add Ada Nguyen with `ada@example.test` and Zoe Shaw with `zoe@example.test` in your fixture workspace. Queue and download a fresh export using the release binary’s `queue:work --stop-when-empty` command. Run the comparator again using that download as the Rust JSON input.
4. Plan the traffic switch in writing. Keep PHP as the authoritative writer and session owner while comparing normalised payloads and measuring the Rust read path with representative traffic. Define the error-rate or latency limit that returns traffic to PHP. Rehearse switching traffic back and checking the same data before expanding scope. Run forward-only schema changes so both builds can work during rollback.

## Verify it

Use `curl --fail http://localhost:8000/up` on the release binary. Sign in and verify the feed, worker and download. The checked-in fixtures print `Matched 2 contact(s).` with exit code 0. Change one name in a copy and confirm the comparator prints a `Changed` line and exits 1.

## Try it

**Exercise.** The Rust feed is fast, but a PHP queue still needs to read the same rows tomorrow. When can the PHP database columns be removed?

**Answer.** After remaining readers and writers have been cut over and the rollback window has closed. Keep incompatible cleanup in a later forward migration so the PHP fallback can read the data during the rehearsal.

## Checkpoint

[Browse chapter-14 on GitHub](https://github.com/dalehurley/laravel-rust-crm/tree/chapter-14). [Compare with chapter 13](https://github.com/dalehurley/laravel-rust-crm/compare/chapter-13...chapter-14).

Return to the [course overview](/series/laravel-rust-for-php-developers/).
