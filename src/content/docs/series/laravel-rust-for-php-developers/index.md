---
title: "Laravel Rust for PHP Developers"
description: "Learn Rust through Laravel and build Harbour CRM with contacts, companies, deals, tasks, a JSON feed and queued exports."
series: "laravel-rust-for-php-developers"
difficulty: "Intermediate"
---

Build Harbour CRM with Laravel Rust, React and Inertia. The course assumes experience with Laravel PHP routes, requests, Eloquent and SQL. You can start with no Rust experience.

You’ll run the app early, then learn the Rust you’ll need to build the CRM. You’ll finish with a local release build and a rehearsal for piloting a feature alongside a PHP app.

## How to follow along

Read in order and work from the previous chapter’s tag. Each introduction explains where the feature fits in Harbour CRM and what you need from the previous lesson. The lesson then connects a familiar Laravel PHP concept to Rust and walks you through an example, a check and an exercise. The companion repository uses one commit and tag per chapter. You can fork it or work on your own local branch.

- [Companion repository and setup](https://github.com/dalehurley/laravel-rust-crm)
- [Chapter tags](https://github.com/dalehurley/laravel-rust-crm/tags)
- [Existing Laravel 12 CRM course](/series/build-crm-laravel-12/)
- [Pinned Laravel Rust documentation](https://github.com/laravel/framework-rust/tree/v0.1.3/docs)

## Chapters

### Get started and learn Rust

- [01 · Why Laravel Rust?](/series/laravel-rust-for-php-developers/chapters/01-why-laravel-rust/)
- [02 · Quick start](/series/laravel-rust-for-php-developers/chapters/02-quick-start/)
- [03 · Rust types and Cargo](/series/laravel-rust-for-php-developers/chapters/03-rust-types-and-cargo/)
- [04 · Ownership and borrowing](/series/laravel-rust-for-php-developers/chapters/04-ownership-and-borrowing/)
- [05 · Errors, traits and async](/series/laravel-rust-for-php-developers/chapters/05-errors-traits-and-async/)

### Build the CRM

- [06 · Workspaces and migrations](/series/laravel-rust-for-php-developers/chapters/06-workspaces-and-migrations/)
- [07 · Sessions and team access](/series/laravel-rust-for-php-developers/chapters/07-sessions-and-team-access/)
- [08 · Contacts](/series/laravel-rust-for-php-developers/chapters/08-contacts/)
- [09 · Companies](/series/laravel-rust-for-php-developers/chapters/09-companies/)
- [10 · Deals](/series/laravel-rust-for-php-developers/chapters/10-deals/)
- [11 · Tasks](/series/laravel-rust-for-php-developers/chapters/11-tasks/)

### Export and rehearse a cutover

- [12 · Serve a JSON contact feed](/series/laravel-rust-for-php-developers/chapters/12-json-over-http/)
- [13 · Queue a contacts export](/series/laravel-rust-for-php-developers/chapters/13-queued-exports/)
- [14 · Rehearse a PHP-to-Rust cutover](/series/laravel-rust-for-php-developers/chapters/14-rehearse-a-cutover/)

The app pins Rust 1.99.0 and Laravel Rust v0.1.3. The beta’s APIs can change. Use the tagged dependency and lockfiles when following the chapters.
