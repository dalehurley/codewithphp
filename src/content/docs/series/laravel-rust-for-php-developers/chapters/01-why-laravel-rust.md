---
title: "01 · Why Laravel Rust?"
description: "Understand Laravel Rust’s first beta, what carries over from PHP and how to choose a workload for a pilot."
series: "laravel-rust-for-php-developers"
---

## What you’ll build

Write a one-page decision record for piloting one Laravel PHP feature in Laravel Rust. You’ll need familiarity with Laravel routes, Eloquent and HTTP. There’s no Rust or setup work in this chapter. Allow about 25 minutes to read, work through the Harbour CRM example and write your own record.

Start with a question a team can answer with evidence. Could an equivalent Rust endpoint keep Harbour CRM’s contact feed within its latency target during a sales team’s morning sign-in rush? In chapter 02 you’ll bring up the starter and run a small JSON route. You’ll build the contact feed in chapter 12, then take this decision record into the local cutover rehearsal in chapter 14.

## From Laravel PHP

### Why this is a natural evolution

What made many of us love Laravel PHP was how much time it gave back. Routing, migrations, validation, queues and testing already fit together. We could spend our effort on questions like who can edit a contact or how a deal advances. Laravel Rust brings that full-stack approach to a second language. Taylor Otwell announced the first beta on 1 December 2026 and committed to continued investment in Laravel PHP. That gives the community a way to explore Rust while drawing on years of experience shipping Laravel applications. [Laravel Rust announcement](https://laravel.com/blog/introducing-laravel-for-rust) · [Letter to the Laravel community](https://laravel.com/blog/a-letter-to-the-laravel-community)

Think through a request you know. A signed-in teammate asks for contacts. The route picks a handler, the handler identifies the workspace, a query loads the page of records, and a response returns JSON. You can carry the whole testable contract into Rust, including which fields appear in the response, how pagination is ordered and what a guest receives. The handler and its framework dependencies are written for the new runtime.

| Familiar in Laravel PHP | In the Rust course |
| --- | --- |
| A route calls a controller or closure | A route calls a Rust handler with typed inputs and an explicit return type |
| A Form Request validates input | Incoming values are parsed and validated into a Rust struct |
| Eloquent models and migrations describe persisted data | The Rust framework supplies models, a query builder and migrations |
| Artisan runs application commands | The Rust application exposes commands such as `migrate`. Cargo builds, runs and tests the Rust project |
| An HTTP feature test asserts an observable response | A Rust feature test makes the request and checks the same contract |

[Laravel Rust documentation](https://laravel.com/rust/docs) · [Laravel PHP Eloquent documentation](https://laravel.com/php/docs/13.x/eloquent)

### What Rust changes

- **Types and ownership.** A contact-feed response can declare its fields and types in a struct. When code supplies an incompatible value, the compiler can catch the mismatch before the app runs. Ownership and borrowing describe who controls a value and when other code may read or change it. You’ll practise this with a contact name in chapter 04. Tests still check application behaviour such as workspace isolation and pagination. [The Rust Book on ownership](https://doc.rust-lang.org/book/ch04-00-understanding-ownership.html)
- **Concurrency and resource use.** Laravel Rust uses Axum and Tokio. While an async handler waits on I/O, the runtime can make progress on other work. A slow SQL query still needs attention, and your database connection pool still has a limit. An equivalent workload is the way to find out how much benefit your app gets. [Laravel Rust announcement](https://laravel.com/blog/introducing-laravel-for-rust#extreme-performance-and-async-to-the-core)
- **Builds and ecosystem.** You compile a Rust application for its deployment target. Your team needs to learn the toolchain and verify package equivalents, build times and operational support. The course uses a pinned beta with SQLite. Laravel PHP remains a productive choice when the current app meets its goals and relies on integrations the team already knows how to maintain. [Laravel Rust installation](https://laravel.com/rust/docs) · [Letter to the Laravel community](https://laravel.com/blog/a-letter-to-the-laravel-community#what-about-php)

## Build it

### 1. Read a benchmark like an engineer

Throughput is the number of successful requests served per second. Latency is the time a request takes. A p95 of 111 ms means about 95% of measured requests finished within 111 ms. Start by asking which of these measures reflects the problem your users experience.

| Laravel Cloud test | Laravel PHP | Laravel Rust |
| --- | ---: | ---: |
| Best failure-free ten-second window in a read-only traffic ramp | 97 successful requests/s | 1,774 successful requests/s |
| p95 at a steady 50 requests/s | 111 ms | 93 ms |
| Median cold build phase | 27 s | 3 min 1 s |

The traffic hit two read-only endpoints against a small MySQL dataset. Each framework’s best ramp window can occur at a different load. At the fixed 50 requests per second, both applications handled the offered traffic. If Harbour’s problem occurs at a moderate steady load, the fixed-load comparison gives you a more relevant starting question. If teams deploy fixes frequently, include the build phase in the decision. Run a comparison with your own query, data and traffic pattern. [Benchmark methodology and results](https://laravel.com/blog/laravel-rust-benchmark)

### 2. Draw a small boundary

Pick one read path. Harbour will compare a Rust implementation of `GET /crm/contacts.json` against its PHP counterpart using the same fictional fixture. Keep PHP as the owner of writes, sign-in, session state and all other routes during the rehearsal. Use an isolated Rust app with its own local session for the comparison. Before a live rollout, work out how the new service would receive and verify the caller’s identity without relying on PHP session compatibility.

Write down the contract before you port the handler. For Harbour, a guest requesting JSON gets a 401. A signed-in user sees only contacts in their workspace. Both implementations need equivalent fields, stable ordering and pagination. Add a second workspace to your synthetic data so your checks can actually catch a scoping mistake. If your candidate needs a Composer package, write down what that package does and how you’ll verify equivalent behaviour. A reusable React component or JSON fixture can save work even when the handler changes.

### 3. Fill in a pilot decision record

The numbers below are fictional. They show what a decision looks like when the team can verify it.

| Field | Harbour CRM example |
| --- | --- |
| Candidate and user problem | Pilot the read-only contact feed. A morning burst delays the first page of contacts. |
| PHP baseline | At 50 requests/s for five minutes, p95 is 240 ms and 0.2% of requests fail. |
| Comparison | Run both implementations in the same environment with the same fixture of 5,000 contacts, page size of 20, request mix and warm-up. Record p95, error rate and peak process memory. |
| Pass criteria | Rust p95 at or below 180 ms and error rate at or below 0.2%. The contract checks must all pass, including the second-workspace case. |
| Dependency to prove | The Rust authorization check correctly resolves workspace membership from the authenticated caller. PHP retains the write and session boundaries. |
| Decision and fallback | Keep the pilot local until it passes. For a later controlled rollout, the on-call engineer sends the feed back to PHP if p95 exceeds 240 ms or errors rise above 0.2% over five minutes. A contract or workspace-isolation failure stops the rollout immediately. |

Copy the field names and write a record for your own Laravel app. If you lack measurements, mark the baseline as **to measure** and describe how you’ll obtain it. Give the record a date and save it for chapter 14. If you’re following along without a PHP app, use the Harbour example as your starting point.

## Verify it

Check each part of your decision before you move on.

- Can you point to one route and state the problem from the user’s perspective?
- Could another developer rerun both measurements with the same data, request rate and window?
- Can a contract test distinguish a guest, a member and a member of another workspace?
- Have you named a dependency or integration you have to prove before sending live traffic?
- Does someone own the fallback and know exactly when to use it?

Apply the checks to the worked example. Suppose Rust reaches 160 ms at p95 with a 0.1% error rate, but a cross-workspace response contains an extra contact. The timing checks pass. The pilot fails because the response violates the contract. Keep traffic on PHP and add a regression check before rerunning the comparison.

## Try it

**Exercise.** A billing dashboard peaks at 8 requests/s. Its p95 is 95 ms against a target of 150 ms. An important PHP billing integration needs an upgrade this quarter. A teammate proposes moving sign-in and the dashboard to Rust to get the benchmark’s 18× multiplier. What would you do this quarter, and what evidence would change your mind?

**Answer.** Upgrade the integration in PHP. The dashboard already meets its latency target, and moving sign-in creates a second piece of work with its own session and authorization requirements. If the team wants to learn Rust now, run a read-only pilot on fictional data and cap the time you spend on it. Revisit a Rust rollout when you have a measured constraint, a verified integration path and a candidate with a clean fallback.

## Checkpoint

The chapter 01 tag is the pinned starting point for Harbour CRM. Browse `Cargo.toml`, `Cargo.lock` and `rust-toolchain.toml` to see which framework and toolchain Chapter 2 will use. The starter has an `/api/version` example. In the next chapter you’ll run the starter locally and add `/api/crm-status` with its own feature test. [Browse chapter-01 on GitHub](https://github.com/dalehurley/laravel-rust-crm/tree/chapter-01) · [Compare chapter-01 with chapter-02](https://github.com/dalehurley/laravel-rust-crm/compare/chapter-01...chapter-02)

Continue to [02 · Quick start](/series/laravel-rust-for-php-developers/chapters/02-quick-start/).
