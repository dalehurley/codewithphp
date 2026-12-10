---
title: "Laravel Rust for PHP Developers"
description: "Learn Rust through Laravel and build Harbour CRM with contacts, companies, deals, tasks, a JSON feed and queued exports."
series: "laravel-rust-for-php-developers"
difficulty: "Intermediate"
---

Harbour’s sales team has a spreadsheet full of contacts. It works until two people follow up on the same deal and each thinks the other sent the quote. We’ll build **Harbour CRM**, a small app where the team can find the right person, see where a deal stands and remember what to do next.

If you’ve built Laravel routes, handled requests and worked with Eloquent and SQL, you’re ready. You can start with no Rust experience. We’ll use Laravel Rust on the server and React with Inertia for the screens you build.

[Start Chapter 1 · Why Laravel Rust?](/series/laravel-rust-for-php-developers/chapters/01-why-laravel-rust/)

## How to follow along

Start with one request in Chapter 1. In Chapter 2 you’ll install the Laravel CLI, generate your own app and write its first status route. Keep building in that project. The deal stage you model near the start, for example, becomes the set of columns on the sales board you’ll write later.

Write the files and changes in each lesson as you go. The GitHub tags show the finished code for reference, so you can compare your result or see how two chapters differ. This edition uses Laravel CLI 0.5.2, Laravel Rust v0.3.0, Rust 1.99.0 and SQLite.

## Chapters

### Get the app running and learn Rust

Start by tracing a familiar Laravel request. Once the starter is running, model a deal stage, work with a contact name and turn an invalid URL into a useful HTTP response.

- [01 · Why Laravel Rust?](/series/laravel-rust-for-php-developers/chapters/01-why-laravel-rust/)
- [02 · Quick start](/series/laravel-rust-for-php-developers/chapters/02-quick-start/)
- [03 · Rust types and Cargo](/series/laravel-rust-for-php-developers/chapters/03-rust-types-and-cargo/)
- [04 · Ownership and borrowing](/series/laravel-rust-for-php-developers/chapters/04-ownership-and-borrowing/)
- [05 · Errors, traits and async](/series/laravel-rust-for-php-developers/chapters/05-errors-traits-and-async/)

### Build the screens the sales team needs

Give each team a workspace and let people sign in as editors or viewers. Add contacts and companies, bring back the deal stages for the sales board, and give the team a place to track follow-up tasks.

- [06 · Workspaces and migrations](/series/laravel-rust-for-php-developers/chapters/06-workspaces-and-migrations/)
- [07 · Sessions and team access](/series/laravel-rust-for-php-developers/chapters/07-sessions-and-team-access/)
- [08 · Contacts](/series/laravel-rust-for-php-developers/chapters/08-contacts/)
- [09 · Companies](/series/laravel-rust-for-php-developers/chapters/09-companies/)
- [10 · Deals](/series/laravel-rust-for-php-developers/chapters/10-deals/)
- [11 · Tasks](/series/laravel-rust-for-php-developers/chapters/11-tasks/)

### Take one feature from code to release

Serve a page of contacts as JSON, and let a worker assemble a downloadable file. Finish by running a release build locally, comparing sample data from PHP and Rust, and rehearsing how to move a read-only endpoint and send it back to PHP.

- [12 · Serve a JSON contact feed](/series/laravel-rust-for-php-developers/chapters/12-json-over-http/)
- [13 · Queue a contacts export](/series/laravel-rust-for-php-developers/chapters/13-queued-exports/)
- [14 · Rehearse a PHP-to-Rust cutover](/series/laravel-rust-for-php-developers/chapters/14-rehearse-a-cutover/)

## Course materials

- [Harbour CRM reference code](https://github.com/dalehurley/laravel-rust-crm)
- [GitHub chapter tags](https://github.com/dalehurley/laravel-rust-crm/tags)
- [Pinned Laravel Rust documentation](https://github.com/laravel/rust-framework/tree/v0.3.0/docs)
- [Build a CRM with Laravel 12](/series/build-crm-laravel-12/)
