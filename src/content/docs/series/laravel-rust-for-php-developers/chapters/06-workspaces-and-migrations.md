---
title: "06 · Workspaces and migrations"
description: "Use forward-only migrations and typed models to store a user’s Harbour CRM workspace and editor permission."
series: "laravel-rust-for-php-developers"
---

## Introduction

So far, Harbour CRM has a status route and some small Rust types. A team CRM also needs to know which team it is serving. A workspace represents one team’s data, and each user in this course belongs to at most one workspace.

You’ll make that relationship part of the database and distinguish people who can edit records from those who can only view them. That gives the sign-in and permissions chapter something concrete to check.

## What you’ll build

Persist workspaces and assign a user to one workspace with an explicit editor flag. Chapter 07 adds the session and checks those fields on requests.

## From Laravel PHP

Use database migrations for deliberate schema changes and Eloquent-style models for application queries. Laravel Rust compiles migration code into the binary and runs migrations forward. Leave already-applied migration files intact and add a new migration when the schema changes. [Pinned migration guide](https://github.com/laravel/framework-rust/blob/v0.1.3/docs/migrations.md)

## Build it

1. In `database/migrations/`, create `workspaces` with an integer ID, unique name and timestamps. Pass an `&mut AnyTransaction<'_>` to `migrate` and call `tx.schema().create(...).await`.
2. Add a second migration for `users`. Give existing users a nullable `workspace_id` and default `can_edit` to false. If a workspace is deleted, the foreign key sets the user’s workspace to NULL. This preserves users from the previous checkpoint without silently giving them access.

   ```rust
   tx.schema()
       .alter("users", |table| {
           table.foreign_id("workspace_id").nullable().constrained().null_on_delete();
           table.boolean("can_edit").default(false);
       })
       .await
   ```

3. Add the `Workspace` model with `#[model]`. Update `User` with `workspace_id: Option<i64>` and `#[default] pub can_edit: bool` to mirror the database. Export the model from `src/models/mod.rs`. [Pinned model guide](https://github.com/laravel/framework-rust/blob/v0.1.3/docs/models.md)

## Verify it

Run `cargo run --locked -- migrate` with the SQLite file from chapter 02 or a clean database. Then run `cargo test --locked --test workspaces`. The test creates a workspace and a member, then verifies both the persisted workspace ID and the default viewer permission.

## Try it

**Exercise.** Your next app permits people to belong to two workspaces. Where would the role go?

**Answer.** Put it on a membership join table keyed by user and workspace. Resolve the current workspace per request and validate that membership. This course uses one workspace per user so the visibility rule stays easy to follow.

## Checkpoint

[Browse chapter-06 on GitHub](https://github.com/dalehurley/laravel-rust-crm/tree/chapter-06). [Compare with chapter 05](https://github.com/dalehurley/laravel-rust-crm/compare/chapter-05...chapter-06).

Next chapter: [07 · Sessions and team access](/series/laravel-rust-for-php-developers/chapters/07-sessions-and-team-access/).
