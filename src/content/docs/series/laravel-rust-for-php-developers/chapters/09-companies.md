---
title: "09 · Companies"
description: "Add tenant-scoped companies and safely attach a contact to an optional company."
series: "laravel-rust-for-php-developers"
---

## Introduction

A list of people is a good start, but the team also needs to know where they work. Some contacts will have a company, others won’t, and the database already contains contacts from the previous chapter.

You’ll add companies and let an editor assign or clear a contact’s company. The company selector will show options from the current workspace, and the server will check the selected company when the form is submitted.

## What you’ll build

Create companies and connect contacts to them. An existing contact with no company remains valid.

## From Laravel PHP

A contact still belongs to a company in domain terms. The course uses the foreign key and an explicit workspace-scoped lookup. Laravel Rust also supports typed relationship declarations and explicit eager loading when you need related models. [Pinned relationships guide](https://github.com/laravel/framework-rust/blob/v0.1.3/docs/model-relationships.md)

## Build it

1. Create `companies` with a workspace foreign key, name and timestamps. Add nullable `company_id` to contacts in a separate forward migration. If a company is later removed, the database clears the contact’s link.
2. Build the `Company` model and a workspace-filtered list in `Company::list`. Add the companies page and its editor-only create handler. Show the same workspace’s companies in the contact form.
3. Extend the typed contact input with `Option<i64>`. The form turns its empty choice into null and a selected ID into a number. Validate the association on both create and update. The request may provide a company ID, so the server must verify the company’s workspace.

   ```rust
   if let Some(id) = id {
       Company::in_workspace(id, workspace).await?;
   }
   ```

4. Keep each table and query usable with pre-existing contacts. The Contacts page maps a null company to “No company” and lets the editor clear the association.

## Verify it

Run migrations and rebuild the assets. Run `cargo test --locked --test contacts`. The company test creates a company, rejects a cross-workspace selection with 404, accepts a company in the editor’s workspace and checks the persisted association. In the browser, assign a company to a contact, then select **No company** and save.

## Try it

**Exercise.** Why is a foreign key alone insufficient for company selection?

**Answer.** It confirms the company exists. Scope the lookup by workspace too so the handler enforces the same boundary as every contact query.

## Checkpoint

[Browse chapter-09 on GitHub](https://github.com/dalehurley/laravel-rust-crm/tree/chapter-09). [Compare with chapter 08](https://github.com/dalehurley/laravel-rust-crm/compare/chapter-08...chapter-09).

Next chapter: [10 · Deals](/series/laravel-rust-for-php-developers/chapters/10-deals/).
