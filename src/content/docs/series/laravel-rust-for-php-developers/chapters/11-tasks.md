---
title: "11 · Tasks"
description: "Schedule workspace tasks by calendar date and implement a repeatable completion action."
series: "laravel-rust-for-php-developers"
---

## Introduction

A sales pipeline shows where a deal stands. The team also needs to remember what to do next and when, whether that’s calling a contact or sending a quote. A due date describes a day on the calendar. Completing a task records a particular instant.

You’ll put both kinds of time into the model and build a task list. You’ll also check what happens if an editor sends the completion request twice.

## What you’ll build

Create follow-up tasks, order them by due date and mark them complete. A repeated completion preserves the first completion time.

## From Laravel PHP

A due date is a calendar date such as 2027-01-12. An event such as task completion happened at an instant. Model the first with `civil::Date` and the second with `Option<Timestamp>`. [Pinned dates and time guide](https://github.com/laravel/framework-rust/blob/v0.1.3/docs/time.md)

## Build it

1. Create the `tasks` table with `title`, `due_on` and nullable `completed_at`. Index workspace, due date and ID. Map those fields to the typed `Task` model.
2. Add a workspace-scoped list sorted by date then ID. Validate `TaskInput` and accept a typed date from the form. The React page uses a date input, displays the date string and shows a completion button for the editor.
3. Add a task-completion sub-resource. Scope it to the editor’s workspace and task ID, confirm the task exists and update only an incomplete row. Repeating the request succeeds while keeping the original timestamp.

   ```rust
   update!(tasks.filter(Task::completed_at.is_null()) {
       completed_at: Some(laravel::now()),
   })
   .await?;
   ```

## Verify it

Run migrations and rebuild assets. Run `cargo test --locked --test tasks`. The test adds Jan 15 before Jan 12, confirms Jan 12 appears first and completes the same task twice. It compares the final completion timestamp with the timestamp from the first request.

## Try it

**Exercise.** A customer in Sydney reports a follow-up due on 12 January as 11 January in another timezone. What is likely wrong?

**Answer.** Check for conversion of a date-only value into a zoned instant. Keep the calendar date as a date end to end and handle due-time notifications separately if the product adds them.

## Checkpoint

[Browse chapter-11 on GitHub](https://github.com/dalehurley/laravel-rust-crm/tree/chapter-11). [Compare with chapter 10](https://github.com/dalehurley/laravel-rust-crm/compare/chapter-10...chapter-11).

Next chapter: [12 · Serve a JSON contact feed](/series/laravel-rust-for-php-developers/chapters/12-json-over-http/).
