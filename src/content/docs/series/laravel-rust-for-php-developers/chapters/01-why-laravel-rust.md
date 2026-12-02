---
title: "01 · Why Laravel Rust?"
description: "Understand Laravel Rust’s first beta, what carries over from PHP and how to choose a workload for a pilot."
series: "laravel-rust-for-php-developers"
---

## What you’ll build

Write a one-page decision for a Laravel team considering Rust. You will use that decision again in chapter 14, when you rehearse moving a feature and returning traffic to PHP.

## From Laravel PHP

Laravel PHP taught us to organise an application around requests, validation, models, queues and tests. Those conventions survive a language change. The beta brings them to a framework built on Axum and Tokio. You still decide what a handler accepts, where it gets data and which rules a request must satisfy. Rust asks you to express those decisions in types that the compiler can check.

Laravel PHP remains a good place to build and maintain web applications. It has mature packages, familiar tooling and a community that knows how to run it. The move that makes sense for this community is to learn another implementation of familiar ideas and apply it where it earns its keep. Laravel describes continued investment in PHP alongside Rust. [Framework announcement](https://laravel.com/blog/introducing-laravel-for-rust) · [Community letter](https://laravel.com/blog/a-letter-to-the-laravel-community)

## Build it

1. Pick a measurable problem. Suppose the contacts feed spends most of its time waiting on independent I/O, or needs to handle bursts within a fixed memory budget. Record the current error rate, p95 latency and memory, then define a success threshold for the same traffic and dataset.
2. Read Laravel’s benchmark method. The study reports 1,774 successful requests per second for Rust and 97 for Laravel PHP in each implementation’s best successful ten-second window on a small, read-only MySQL workload. The reported median cold Cloud build also took about three minutes for Rust and 27 seconds for PHP. Measure the cost of builds and staff time alongside runtime behaviour. [Benchmark methodology and results](https://laravel.com/blog/laravel-rust-benchmark)
3. Inventory dependencies before touching an existing app. Reuse the HTTP contract, database knowledge, acceptance tests and compatible Inertia components. Reimplement PHP handlers and confirm an equivalent for every package, queue format and authentication dependency used by the pilot.
4. Choose a rollback boundary. Keep writes and sign-in on the PHP side while you compare a Rust read-only response on sanitised fixtures. Decide what will return the endpoint to PHP and who can make that switch.

## Verify it

Read your decision aloud. It should name a workload, the measurement window, a comparison baseline, a dependency that needs checking and a route back to PHP. If the only metric is “18× faster”, replace it with a target tied to your own workload.

## Try it

**Exercise.** An existing Laravel PHP app comfortably meets its latency targets. Its team needs to upgrade an important Composer integration this quarter. Which work gives you more evidence about Rust, rewriting sign-in or testing a small contacts feed on copied data?

**Answer.** A small feed provides directly comparable responses and performance measurements while the PHP integration work continues. Keep ownership of writes and sessions clear during the trial.

## Checkpoint

[Browse chapter-01 on GitHub](https://github.com/dalehurley/laravel-rust-crm/tree/chapter-01).

Next chapter: [02 · Quick start](/series/laravel-rust-for-php-developers/chapters/02-quick-start/).
