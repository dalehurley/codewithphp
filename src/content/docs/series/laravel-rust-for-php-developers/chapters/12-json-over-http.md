---
title: "12 · Serve a JSON contact feed"
description: "Shape a paginated response and reuse the existing Laravel Rust session boundary."
series: "laravel-rust-for-php-developers"
---

## Introduction

The Contacts page already shows the right people to a signed-in teammate. Sometimes the same app needs those records as structured data instead of a rendered page. A JSON feed needs to say which fields it exposes, how it orders them and how a caller moves to the next page.

You’ll reuse the workspace and session checks from the CRM and return a deliberately shaped JSON response. This is the read-only route we looked at in Chapter 1.

## What you’ll build

Open `/crm/contacts.json?page=1` while signed in. The feed exposes the current workspace’s contacts and pagination metadata with a deliberate field list.

## From Laravel PHP

A Laravel PHP API Resource describes the JSON contract separately from the model. Here, `ContactSummary` makes the response fields explicit, and the paginator maps each model to the summary. Authentication stays with the web group because this exercise serves the signed-in application. [Pinned pagination guide](https://github.com/laravel/framework-rust/blob/v0.1.3/docs/pagination.md)

## Build it

1. In `src/models/contact.rs`, define a serialisable `ContactSummary` with ID, name, email and optional company ID. Implement `From<Contact>` by moving those fields into the new value.
2. In `contact_feed.rs`, use the same workspace filter as Contacts, then apply a predictable order and page size. Mapping the page preserves its pagination metadata.

   ```rust
   let page = Contact::query()
       .filter(Contact::workspace_id.eq(user.require_workspace()?))
       .order_by(Contact::name.asc())
       .order_by(Contact::id.asc())
       .paginate(20)
       .await?
       .map(ContactSummary::from);
   ```

3. Register the feed under `Authenticate` in `src/routes/web.rs`. Link to it with a normal browser anchor so it opens a JSON document. A guest asking for JSON receives 401. A guest navigating as an HTML client is redirected to login.

## Verify it

Run `cargo test --locked --test contact_feed`. The test seeds two contacts for one workspace and one for another and checks access, ordering and JSON shape. For a manual check, add two contacts in reverse alphabetical order and follow **Contact feed (JSON)** from the Contacts page.

## Try it

**Exercise.** A mobile client needs to call the feed without a browser session. What must change?

**Answer.** Design and test a stateless credential flow with a request guard and revocation. Preserve tenant scope and the JSON contract. Read the framework’s request-guard API before choosing a token scheme. [Pinned authentication guide](https://github.com/laravel/framework-rust/blob/v0.1.3/docs/authentication.md#request-guards)

## Checkpoint

[Browse chapter-12 on GitHub](https://github.com/dalehurley/laravel-rust-crm/tree/chapter-12). [Compare with chapter 11](https://github.com/dalehurley/laravel-rust-crm/compare/chapter-11...chapter-12).

Next chapter: [13 · Queue a contacts export](/series/laravel-rust-for-php-developers/chapters/13-queued-exports/).
