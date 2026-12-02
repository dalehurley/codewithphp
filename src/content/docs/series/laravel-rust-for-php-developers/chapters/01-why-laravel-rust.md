---
title: "01 · Why Laravel Rust?"
description: "Meet Laravel Rust, see how your Laravel PHP experience carries over and get to know the CRM you’ll build."
series: "laravel-rust-for-php-developers"
---

## Introduction

If you’ve built a Laravel app in PHP, you already know the shape of the app we’re about to build. A route receives a request, a handler checks what the user can do, and a model loads or saves the data. Laravel Rust brings those conventions to a web framework written in Rust. Laravel released its first beta on 1 December 2026 and has said it will keep investing in Laravel PHP. [Laravel Rust announcement](https://laravel.com/blog/introducing-laravel-for-rust) · [Letter to the Laravel community](https://laravel.com/blog/a-letter-to-the-laravel-community)

Over this course, you’ll build Harbour CRM for a small sales team. It starts with a single route and grows into an app where teammates sign in, keep track of contacts and companies, move deals through a pipeline and schedule follow-ups. Each feature gives you a reason to learn a piece of Rust.

Why might you reach for Rust when you already know a productive framework? Start with a familiar request in Harbour CRM. A teammate signs in and opens the contact list. Follow what carries over from PHP, what the Rust compiler can check for you and where performance might make a practical difference.

## What you’ll learn

By the end of this chapter you’ll be able to explain what Laravel Rust shares with Laravel PHP, name a few ways Rust changes the work, and read a framework benchmark without confusing throughput with request latency. You can do this chapter with your existing Laravel knowledge. The local setup and your first route come next.

## From Laravel PHP

### Why this is a natural evolution

What made many of us love Laravel PHP was how much time it gave back. Routing, migrations, validation, queues and testing already fit together. We could spend our effort on questions like who can edit a contact or how a deal advances. The same approach works in Rust. You’ll have new tools to learn, and you’ll recognise the problems they help you solve.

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

## Work through a CRM example

### What Laravel’s benchmark tells us

Throughput is the number of successful requests served per second. Latency is the time a request takes. A p95 of 111 ms means about 95% of measured requests finished within 111 ms. Start by asking which of these measures reflects the problem your users experience.

| Laravel Cloud test | Laravel PHP | Laravel Rust |
| --- | ---: | ---: |
| Best failure-free ten-second window in a read-only traffic ramp | 97 successful requests/s | 1,774 successful requests/s |
| p95 at a steady 50 requests/s | 111 ms | 93 ms |
| Median cold build phase | 27 s | 3 min 1 s |

The traffic hit two read-only endpoints against a small MySQL dataset. Each framework’s best ramp window can occur at a different load. At the fixed 50 requests per second, both applications handled the offered traffic. If Harbour’s contact list is slow first thing in the morning, you’d want to know how long the list takes to load under that morning traffic. The benchmark gives you a reason to measure it and shows why the work of compiling the app belongs in the comparison too. [Benchmark methodology and results](https://laravel.com/blog/laravel-rust-benchmark)

### What a contact feed has to get right

Imagine that the sales team’s contact list reads from a Laravel PHP endpoint and you want to try implementing that endpoint in Rust. Either version should list the same contacts, in the same order, with the same fields. A guest who requests JSON should get a 401. A signed-in teammate should see only their own workspace, the part of the app that holds their team’s records.

That gives you a useful first comparison. Put two fictional workspaces in your test data and make the same requests in both apps. Once the results agree, compare timings with the same data and traffic. The exercise stays small because the feed only reads contacts. PHP can keep handling edits and sign-in while you try the Rust version locally.

In Chapter 12 you’ll build that feed in Harbour CRM. In Chapter 14 you’ll run the compiled app, compare sample data and practise returning traffic to PHP. For now, use the contact feed to see how the Laravel knowledge you already have applies to Rust.

## Check your understanding

Suppose the Rust feed responds faster under the same load, but its response contains a contact from another workspace. Would you send users to it?

Keep serving the PHP feed. The Rust version needs to pass the same workspace checks before its performance helps the team. Use a test with two workspaces to prove that each caller only gets their own contacts.

## Try it

**Exercise.** A billing dashboard peaks at 8 requests/s. Its p95 is 95 ms against a target of 150 ms. An important PHP billing integration needs an upgrade this quarter. A teammate proposes moving sign-in and the dashboard to Rust to get the benchmark’s 18× multiplier. What would you do this quarter, and what evidence would change your mind?

**Answer.** Upgrade the integration in PHP. The dashboard already meets its latency target, and moving sign-in would mean rebuilding and testing authentication. The benchmark measured throughput on a different workload. A measured problem in your own app would give you a reason to compare an equivalent Rust implementation.

## Checkpoint

The chapter 01 tag is the pinned starting point for Harbour CRM. Browse `Cargo.toml`, `Cargo.lock` and `rust-toolchain.toml` to see which framework and toolchain Chapter 2 will use. The starter has an `/api/version` example. In the next chapter you’ll run the starter locally and add `/api/crm-status` with its own feature test. [Browse chapter-01 on GitHub](https://github.com/dalehurley/laravel-rust-crm/tree/chapter-01) · [Compare chapter-01 with chapter-02](https://github.com/dalehurley/laravel-rust-crm/compare/chapter-01...chapter-02)

Continue to [02 · Quick start](/series/laravel-rust-for-php-developers/chapters/02-quick-start/).
