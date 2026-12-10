---
title: "Laravel Rust for PHP Developers"
description: "Learn Rust through Laravel and build Harbour CRM with contacts, companies, deals, tasks, a JSON feed and queued exports."
series: "laravel-rust-for-php-developers"
difficulty: "Intermediate"
---

Laravel Rust is a web framework that brings familiar Laravel patterns for routing, validation, database access and queues to Rust. This course is for Laravel PHP developers who want to build their first Rust web app. You can start with no Rust experience.

You’ll build **Harbour CRM**, a small app for managing contacts, deals and follow-up tasks. You’ll write the backend in Rust and use React with Inertia for the screens. As you build, you’ll see how familiar Laravel routes, Eloquent queries and feature tests translate to Rust.

You’ll start with one JSON route and work up to a running CRM with a contact feed and an export worker. In the final chapter, you’ll build a local release and rehearse moving one read-only endpoint from PHP to Rust, checking the response and switching back if it differs.

[Start Chapter 1 · Why Laravel Rust?](/series/laravel-rust-for-php-developers/chapters/01-why-laravel-rust/)

## How to follow along

Follow one workspace-scoped request in Chapter 1, then generate your own app in Chapter 2 and keep adding to it. The deal stage you model early becomes a database field and a column on the board. The contact list you build becomes a JSON feed, a queued export and the feature you move in the cutover rehearsal.

Write the files as you go. Use each GitHub checkpoint to compare your work. The course uses Laravel CLI 0.5.2, Laravel Rust v0.3.0, Rust 1.99.0 and SQLite. You’ll also use the `sqlite3` command from Chapter 6 and Python 3 for the final rehearsal.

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

Prove that the contact feed returns the right rows, run the export worker, then rehearse moving that read path to Rust and switching back to PHP. Finish by applying the same checks to a deals endpoint you design yourself.

- [12 · Serve a JSON contact feed](/series/laravel-rust-for-php-developers/chapters/12-json-over-http/)
- [13 · Queue a contacts export](/series/laravel-rust-for-php-developers/chapters/13-queued-exports/)
- [14 · Rehearse a PHP-to-Rust cutover](/series/laravel-rust-for-php-developers/chapters/14-rehearse-a-cutover/)

## Course materials

- [Harbour CRM reference code](https://github.com/dalehurley/laravel-rust-crm/tree/v0.3.0-chapter-14)
- [GitHub chapter tags](https://github.com/dalehurley/laravel-rust-crm/tags)
- [Pinned Laravel Rust documentation](https://github.com/laravel/rust-framework/tree/v0.3.0/docs)
- [Build a CRM with Laravel 12](/series/build-crm-laravel-12/)
