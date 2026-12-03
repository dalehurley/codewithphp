---
title: "07 · Sessions and team access"
description: "Use Laravel Rust session authentication, Inertia and workspace permissions to start a team CRM."
series: "laravel-rust-for-php-developers"
---

## Introduction

The database now knows which workspace a user belongs to and whether they can edit. The app still needs to identify the person making each request. Signing in answers who they are. Checking their role answers whether they can change this workspace’s records.

You’ll connect those two steps and use local demo accounts to see what an editor and a viewer can do. The Contacts page in the next chapter will use those same checks.

## What you’ll build

Add a login and an authenticated workspace dashboard. Seed two local accounts so you can see how the editor and viewer experiences differ.

## From Laravel PHP

Laravel’s web group provides sessions and CSRF protections. The session guard resolves the user, and workspace permission determines what they can do. In Rust, protected handlers use `Authenticated<User>` to get an authenticated principal. The skeleton already registers the session guard in `src/app.rs`. [Pinned authentication guide](https://github.com/laravel/framework-rust/blob/v0.1.3/docs/authentication.md)

## Build it

1. In `src/http/handlers/auth.rs`, mark the login page with `#[laravel::auth::page(login)]` and render `Crm/Login`. Use a typed login struct with an email and `Password`. Throttle password attempts by normalised email and client IP, then call `auth.attempt`. On success redirect to the intended path or the CRM dashboard.
2. In `src/routes/web.rs`, put login routes behind `RedirectIfAuthenticated` and the dashboard and logout behind `Authenticate`. On logout call `auth.logout()` and clear the Inertia history under the encrypted-history setup.
3. In `src/models/user.rs`, add `require_workspace()` and `editor_workspace()`. Both return the signed-in user's workspace ID or a 403. The second also requires `can_edit`. Render the name and role in the workspace dashboard. Hide write controls for viewers and keep the permission check on every write handler.
4. Add the local seeder in `database/seeders/mod.rs`. It checks app environment before adding the editor and viewer. Keep known fixture passwords in a local synthetic database, and keep the password hashes out of serialised props.

## Verify it

Run `cargo test --locked --test workspaces`. Confirm an unauthenticated request redirects to `/login`, a member sees their workspace and valid credentials redirect to `/crm`. For a browser check run `cargo run --locked -- db:seed`, rebuild assets with `npm run build`, start the app and sign in at `/login` using `editor@example.test` or `viewer@example.test` with `harbour-local-demo`.

## Try it

**Exercise.** Would hiding an edit button in React keep a viewer from making a write request?

**Answer.** The browser controls are only presentation. The handler must call `editor_workspace()` and use the returned ID to scope its query. Chapter 08 sends a real viewer request and asserts 403.

## Checkpoint

[Browse chapter-07 on GitHub](https://github.com/dalehurley/laravel-rust-crm/tree/chapter-07). [Compare with chapter 06](https://github.com/dalehurley/laravel-rust-crm/compare/chapter-06...chapter-07).

Next chapter: [08 · Contacts](/series/laravel-rust-for-php-developers/chapters/08-contacts/).
