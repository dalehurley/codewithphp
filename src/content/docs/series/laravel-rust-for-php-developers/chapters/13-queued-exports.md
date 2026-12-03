---
title: "13 · Queue a contacts export"
description: "Dispatch a workspace-scoped export, run a real SQLite worker and download the latest completed snapshot."
series: "laravel-rust-for-php-developers"
---

## Introduction

The contact feed returns one page at a time. An editor who needs a file of contacts can ask the app to prepare an export. A queue lets the request return promptly while a worker assembles the file and saves it for download.

You’ll reuse the contact fields from Chapter 12, follow one job through the local queue and check that the download contains the current workspace’s completed export.

## What you’ll build

Add a button that queues a workspace’s contacts for JSON export. Refresh Contacts after the worker runs to download the latest completed snapshot.

## From Laravel PHP

Dispatching a job feels familiar. Laravel Rust discovers compiled `#[job]` types. The job receives a workspace ID as plain serialisable data. It later queries the contacts independently of the HTTP request. [Pinned queues guide](https://github.com/laravel/framework-rust/blob/v0.1.3/docs/queues.md)

## Build it

1. Migrate `contact_exports` with a unique workspace ID, export contents and generation time. Use the database queue from the skeleton’s jobs migration. Keep each workspace’s completed snapshot in one row.
2. Add `ExportContacts` to `src/jobs/` and declare the modules in `src/lib.rs` and `src/jobs/mod.rs`. Derive `Queueable`, add `#[job(tries = 3)]` and scope the query using the job’s ID. Convert to `ContactSummary` from chapter 12, then serialise the results.
3. Upsert the snapshot by workspace ID. Repeated execution replaces that workspace’s snapshot, which keeps one completed row. The lab uses one worker. A 501st contact causes the bounded job to fail and leaves the prior snapshot untouched.
4. Add an editor-only POST to dispatch the export and a workspace-scoped GET for the completed download. Return the export with private no-store caching. The Contacts page labels the completed result with its generation time. The contents reflect the data read by the worker.

## Verify it

Run `cargo run --locked -- migrate`, `npm run build` and `cargo test --locked --test contact_exports`. A queue fake checks the dispatched workspace ID. Direct job tests check repeated writes and download isolation.

Sign in as the editor, add Ada and click **Queue contact export**. In a second terminal in the same checkout, run `cargo run --locked -- queue:work --stop-when-empty`. Refresh Contacts and download the snapshot. Verify that Ada is present. Before the first successful run the download route returns 404. Use `cargo run --locked -- queue:failed` to inspect a failed job.

## Try it

**Exercise.** How would you handle 100,000 contacts?

**Answer.** Read contacts in stable chunks and stream them to a private storage destination. Track completion separately from the request, test the retry behaviour, and authorise any generated download link. A long-running multi-step export is also a candidate for a durable workflow.

## Checkpoint

[Browse chapter-13 on GitHub](https://github.com/dalehurley/laravel-rust-crm/tree/chapter-13). [Compare with chapter 12](https://github.com/dalehurley/laravel-rust-crm/compare/chapter-12...chapter-13).

Next chapter: [14 · Rehearse a PHP-to-Rust cutover](/series/laravel-rust-for-php-developers/chapters/14-rehearse-a-cutover/).
