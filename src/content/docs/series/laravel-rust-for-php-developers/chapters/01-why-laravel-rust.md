---
title: "01 · Why Laravel Rust?"
description: "Meet Laravel Rust, see how your Laravel PHP experience carries over and get to know the CRM you’ll build."
series: "laravel-rust-for-php-developers"
---

## Introduction

A member of North opens Harbour CRM’s contact feed. She sees Ada and Zoe in alphabetical order. The database also holds Sam, who belongs to South. You already know what a Laravel feature test should assert for North.

That request runs through the whole course. You’ll read it here, build it in Chapter 12, and decide whether it’s safe to switch to Rust in Chapter 14.

## Follow one request

The browser asks for `GET /crm/contacts.json?page=1`. The app identifies the signed-in user, finds their workspace, orders the contacts by name and returns a page of JSON. Here’s the first page from the course fixture with just the names shown.

```json
{"data":[{"name":"Ada"},{"name":"Zoe"}]}
```

When a guest sends the same request with `Accept: application/json`, the app returns **401 Unauthorized**. Those are behaviours you can test from either implementation. In [Chapter 12](/series/laravel-rust-for-php-developers/chapters/12-json-over-http/) you’ll build the feed and run the test that checks the order, the guest response and the workspace boundary.

## What Laravel brings to Rust

Laravel Rust is a web framework written in Rust that carries over Laravel’s conventions for routing, validation, database access and more. Laravel released its first beta on 1 December 2026 and committed to continued investment in Laravel PHP. A second implementation gives PHP developers a way into Rust with familiar problems and a community that knows how to solve them. [Laravel Rust announcement](https://laravel.com/blog/introducing-laravel-for-rust) · [Letter to the Laravel community](https://laravel.com/blog/a-letter-to-the-laravel-community)

Start with what you already know from PHP. Decide which user can edit, what the form accepts and what the test should see after saving. The table shows where you’ll express those decisions in Laravel Rust.

| What you already do in Laravel PHP | How you’ll do it in this course |
| --- | --- |
| Send a request to a controller or closure | Register a route and give a Rust handler typed inputs and a return type |
| Validate a form before saving | Parse and validate the request into a Rust struct |
| Use Eloquent and migrations to work with data | Use Laravel Rust’s models, query builder and migrations |
| Run Artisan commands and feature tests | Run app commands through the Laravel CLI. Use Cargo to build and test |

[Laravel Rust documentation](https://laravel.com/rust/docs) · [Laravel PHP Eloquent documentation](https://laravel.com/php/docs/13.x/eloquent)

## Where Rust changes the work

**Rust checks types as it builds.** Chapter 2’s `online` field accepts a `bool`. Put `"yes"` there and compilation stops. A wrong-workspace contact can still have the right types, so you’ll also test which rows the route returns.

**You decide who owns a value.** A `String` can move into another part of the program, or that part can borrow the text. You’ll learn the difference using a contact name in Chapter 4. The same type returns in Chapter 8 when you build the contact form. [The Rust Book on ownership](https://doc.rust-lang.org/book/ch04-00-understanding-ownership.html)

**Waiting for I/O leaves room for other work.** Laravel Rust is built on Axum and Tokio. While a handler is waiting for an async database query, the runtime can run other ready work. The database still has to execute the query, so indexing and connection limits still matter. A Rust app also has a compilation step and a different package ecosystem. Those costs belong in the comparison. [Laravel Rust announcement](https://laravel.com/blog/introducing-laravel-for-rust#extreme-performance-and-async-to-the-core)

## What Laravel’s 18× benchmark measured

If Harbour’s contact feed feels slow, start by measuring how long it takes to return a response. That’s **latency**. **Throughput** counts how many requests the app finishes each second.

In Laravel’s test of two read-only routes, Rust handled **1,774 successful requests per second** in its best error-free ten seconds. PHP handled **97** in its own best window. That’s where 18× comes from. In a separate test at a steady 50 requests per second, about 95% of requests in the reported samples finished within **93 ms in Rust** and **111 ms in PHP**. [Laravel’s benchmark](https://laravel.com/blog/laravel-rust-benchmark)

Use the same requests and fixture data in both apps. First check the response contract, then measure speed under the load you expect. Chapter 14 turns that response check into a cutover decision. [Chapter 14 · Rehearse a PHP-to-Rust cutover](/series/laravel-rust-for-php-developers/chapters/14-rehearse-a-cutover/)

## Try it

Review two responses as you would in a pull request. Decide whether Rust can take over this read path.

Both requests come from a signed-in member of **North**. The response should contain North’s contacts in name order. Ada and Zoe belong to North. Sam belongs to **South**.

**Current PHP response**

```json
{"data":[{"name":"Ada"},{"name":"Zoe"}]}
```

**Rust response to review**

```json
{"data":[{"name":"Ada"},{"name":"Sam"},{"name":"Zoe"}]}
```

1. Read the names in the PHP response in order. That’s the list the North member should see.
2. Compare the Rust list with it. Look for any extra or missing name, or a change in order.
3. Decide **Pass** or **Needs a fix**. If it needs a fix, name the difference you’d flag in a code review.

<details>
<summary>Check your answer</summary>

**Needs a fix.** The PHP response gives North **Ada, Zoe**. The Rust response gives North **Ada, Sam, Zoe**. Sam belongs to South, so the Rust query needs to filter by the signed-in member’s workspace. The corrected response should contain Ada and Zoe in that order. A feature test can check that list every time the route changes.

</details>

## Next, run the app

You’ve defined what a correct response looks like. Start the app and turn that kind of check into a test.

[Continue to Chapter 2 · Quick start](/series/laravel-rust-for-php-developers/chapters/02-quick-start/)

[Chapter 1 reference on GitHub](https://github.com/dalehurley/laravel-rust-crm/tree/v0.3.0-chapter-01) · [Compare with Chapter 2](https://github.com/dalehurley/laravel-rust-crm/compare/v0.3.0-chapter-01...v0.3.0-chapter-02)
