---
title: "01 · Why Laravel Rust?"
description: "Meet Laravel Rust, see how your Laravel PHP experience carries over and get to know the CRM you’ll build."
series: "laravel-rust-for-php-developers"
---

## Introduction

A teammate opens Harbour CRM’s contact feed from the North workspace. Ada and Zoe appear, in that order. Someone in the South workspace has added a contact too. That row belongs to another team and stays out of the response.

If you’ve written a Laravel feature test in PHP, you can probably picture the assertions. That’s our starting point for Rust. We’ll follow one request from the browser to the database, look at the decisions the two frameworks share and see where Rust asks you to be more explicit.

## Follow one request

The browser asks for `GET /crm/contacts.json?page=1`. The app identifies the signed-in user, finds their workspace, orders the contacts by name and returns a page of JSON. Here’s the first page from the course fixture with just the names shown.

```json
{"data":[{"name":"Ada"},{"name":"Zoe"}]}
```

When a guest sends the same request with `Accept: application/json`, the app returns **401 Unauthorized**. Those are behaviours you can test from either implementation. In [Chapter 12](/series/laravel-rust-for-php-developers/chapters/12-json-over-http/) you’ll build the feed and run the test that checks the order, the guest response and the workspace boundary.

## What Laravel brings to Rust

Laravel Rust is a web framework written in Rust that carries over Laravel’s conventions for routing, validation, database access and more. Laravel released its first beta on 1 December 2026 and committed to continued investment in Laravel PHP. A second implementation gives PHP developers a way into Rust with familiar problems and a community that knows how to solve them. [Laravel Rust announcement](https://laravel.com/blog/introducing-laravel-for-rust) · [Letter to the Laravel community](https://laravel.com/blog/a-letter-to-the-laravel-community)

Think about what makes adding a feature in Laravel feel pleasant. Once there’s a place for the route, a way to validate the request and a way to test the response, you can spend more of your time deciding how the feature should work. The Rust framework makes similar decisions about where those pieces belong. The code you write inside them changes.

| What you already do in Laravel PHP | How you’ll do it in this course |
| --- | --- |
| Send a request to a controller or closure | Register a route and give a Rust handler typed inputs and a return type |
| Validate a form before saving | Parse and validate the request into a Rust struct |
| Use Eloquent and migrations to work with data | Use Laravel Rust’s models, query builder and migrations |
| Run Artisan commands and feature tests | Run app commands through the compiled app. Use Cargo to build and run tests |

[Laravel Rust documentation](https://laravel.com/rust/docs) · [Laravel PHP Eloquent documentation](https://laravel.com/php/docs/13.x/eloquent)

## Where Rust changes the work

**The compiler asks for more detail.** In the next chapter the status route declares an `online` field with the type `bool`. You’ll try putting the string `"yes"` there and see the compiler catch it before you send a request. The compiler can check the types you give it. You still write the test that proves North’s contact feed contains only North’s contacts.

**You decide who owns a value.** A `String` can move into another part of the program, or that part can borrow the text. You’ll learn the difference using a contact name in Chapter 4. The same type returns in Chapter 8 when you build the contact form. [The Rust Book on ownership](https://doc.rust-lang.org/book/ch04-00-understanding-ownership.html)

**Waiting for I/O leaves room for other work.** Laravel Rust is built on Axum and Tokio. While a handler is waiting for an async database query, the runtime can run other ready work. The database still has to execute the query, so indexing and connection limits still matter. A Rust app also has a compilation step and a different package ecosystem. Those costs belong in the comparison. [Laravel Rust announcement](https://laravel.com/blog/introducing-laravel-for-rust#extreme-performance-and-async-to-the-core)

## Read the performance claim with the workload in mind

Say the sales team complains that opening Contacts feels slow when everyone starts work. You’d measure latency, which is how long a request takes, and look at the slower end of the distribution. The 95th percentile, or p95, is a point at or below which about 95% of the measured requests finished. Throughput answers a separate question about how many requests the app can serve in a given time.

| Laravel Cloud test | Laravel PHP | Laravel Rust |
| --- | ---: | ---: |
| Best failure-free ten-second window in a read-only traffic ramp | 97 successful requests/s | 1,774 successful requests/s |
| p95 at a steady 50 requests/s | 111 ms | 93 ms |
| Median cold build phase | 27 s | 3 min 1 s |

The headline 18× comes from the first row. The test used two read-only endpoints and a small MySQL dataset. At the same steady rate, both implementations served about 50 requests a second and the p95 values were 18 ms apart. If the team wants the Contacts page to open faster in the morning, the useful experiment is to run the same contact query against the same data and traffic in both implementations. Keep the existing response behaviour in the test, then compare timings. [Benchmark methodology and results](https://laravel.com/blog/laravel-rust-benchmark)

The contact feed is a manageable place to learn. It reads data, so you can try it locally while PHP continues to own sign-in and writes. In [Chapter 14](/series/laravel-rust-for-php-developers/chapters/14-rehearse-a-cutover/) you’ll take that idea through a local release and rehearse sending requests back to PHP.

## Try it

1. The Rust feed returns in half the time, and North’s response includes a contact from South. What needs to happen before you compare the two versions again?
2. Your Laravel PHP billing dashboard meets its latency target. A billing integration needs upgrading this quarter. Someone points to the 18× headline and proposes rewriting the dashboard now. Which work comes first, and what evidence would make you reconsider?

<details>
<summary>Check your answers</summary>

1. Fix how the feed scopes the query and run the test with both workspaces again. Once the responses match, the speed comparison has a useful starting point.
2. Upgrade the billing integration in PHP. Measure a concrete problem in your own app before trying Rust on it. If one turns up, compare the two implementations on an equivalent workload.

</details>

## Next, run the app

In the next lesson you’ll install Laravel’s CLI, generate your own Harbour CRM project and write the code for `/api/crm-status`. Once your route returns JSON, you’ll have an app you can build on throughout the course.

[Continue to Chapter 2 · Quick start](/series/laravel-rust-for-php-developers/chapters/02-quick-start/)

[Browse chapter-01 on GitHub](https://github.com/dalehurley/laravel-rust-crm/tree/chapter-01) · [Compare with chapter-02](https://github.com/dalehurley/laravel-rust-crm/compare/chapter-01...chapter-02)
