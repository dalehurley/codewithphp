---
title: "08 · Contacts"
description: "Create, read, update and delete contacts with typed inputs and workspace-scoped queries."
series: "laravel-rust-for-php-developers"
---

## Introduction

Harbour CRM can sign people in and identify their role. Give the sales team something to work with by adding a shared contact list. When an editor corrects a contact’s email address, the app needs to find that contact in the editor’s own workspace.

You’ll combine the contact-name type from Chapter 4 with a typed form, a scoped database query and the editor permission from Chapter 7. Viewers will be able to read the list while editors can make changes.

## What you’ll build

Add the first real CRM resource. An editor can create, update and delete a contact. A viewer can read their workspace’s contacts.

## From Laravel PHP

`Valid<ContactInput>` serves a similar purpose to receiving a validated PHP Form Request. The type describes the allowed input. Permissions and tenant scope govern what the request is allowed to change. [Pinned validation guide](https://github.com/laravel/framework-rust/blob/v0.1.3/docs/validation.md)

## Build it

1. Create the `contacts` table and `Contact` model with a workspace foreign key, name, email and timestamps. Index the columns used for scope and ordering. Add `Contact::in_workspace` to resolve write targets.

   ```rust
   Self::query()
       .filter(Self::id.eq(id) & Self::workspace_id.eq(workspace))
       .first_or_fail()
       .await
   ```

2. In `contacts.rs`, declare `ContactInput` with required name and email, maximum lengths and email validation. Lowercase the email. Reuse chapter 04’s contact-name type when creating a contact. All writes get the workspace ID from `user.editor_workspace()?`. Creating a contact uses that ID and the validated fields.
3. Register GET, POST, PATCH and DELETE routes under `Authenticate`. Pass the workspace’s contacts to `Crm/Contacts` in name order with ID as the tie-breaker. Use Inertia forms to submit edits and deletions. Render editing controls only for editors.

## Verify it

Run `cargo run --locked -- migrate`, `npm run build` and `cargo test --locked --test contacts`. The success case checks create, update and delete against the test database. The boundary case expects 403 for a viewer write, 422 for malformed JSON email input and 404 when an editor tries to delete a contact outside their workspace.

In the browser, sign in as the editor, add Ada Nguyen, change the name and delete the record. Sign in as the viewer to see the read-only interface.

## Try it

**Exercise.** A request body includes another workspace’s ID. Which ID should be used to create the contact?

**Answer.** Use the ID from `editor_workspace()`. The input struct describes contact fields and the authenticated user establishes ownership.

## Checkpoint

[Browse chapter-08 on GitHub](https://github.com/dalehurley/laravel-rust-crm/tree/chapter-08). [Compare with chapter 07](https://github.com/dalehurley/laravel-rust-crm/compare/chapter-07...chapter-08).

Next chapter: [09 · Companies](/series/laravel-rust-for-php-developers/chapters/09-companies/).
