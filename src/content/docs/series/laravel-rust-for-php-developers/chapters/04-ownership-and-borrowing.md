---
title: "04 · Ownership and borrowing"
description: "Use owned Strings, shared borrows and mutable references to work with contact names."
series: "laravel-rust-for-php-developers"
---

## Introduction

The deal stages you just wrote are small values Rust can copy. A contact’s name is a different kind of value. Its text is stored in a `String`, and the program needs to decide who owns that string and who can borrow it. Imagine showing the name in a list, cleaning up the whitespace a user entered and then saving the cleaned value.

You’ll use those everyday operations to see how moving, borrowing and editing a value work in Rust. The contact form will reuse this type in Chapter 8.

## What you’ll build

Turn an owned string into a contact name, read it, trim it and hand ownership back to the caller. Chapter 08 uses the same type when it saves a contact.

## From Laravel PHP

PHP handles value lifetime for you. In Rust, every owned value has an owner, and the compiler checks that references remain valid while you use them. `String` owns text and `&str` borrows a slice. A shared reference supports reading. An exclusive mutable borrow supports editing. [Rust Book on ownership](https://doc.rust-lang.org/book/ch04-00-understanding-ownership.html)

## Build it

1. In `src/crm/contact_name.rs`, make `pub struct ContactName(String);` and declare the module in `src/crm/mod.rs`. The private field leaves the public interface in control of how callers work with the value.
2. Add `new(name: String) -> Self` and `as_str(&self) -> &str`. Passing the `String` to `new` moves it into the struct. `as_str` returns a reference tied to the receiver.
3. Implement the mutation and consuming methods. `trim` returns a slice of the existing text. `to_owned` produces a new owned string before the field is replaced.

   ```rust
   pub fn trim_in_place(&mut self) {
       self.0 = self.0.trim().to_owned();
   }

   pub fn into_string(self) -> String {
       self.0
   }
   ```

## Verify it

Run `cargo test --locked a_name_can_be_read_then_edited_then_moved`. The test reads a name with leading and trailing spaces, trims through `&mut self`, then asserts that the value moved out is `Ada Nguyen`.

## Try it

**Exercise.** Save `let borrowed = name.as_str();`, call `name.trim_in_place()`, and print `borrowed` afterwards. Why does it fail?

**Answer.** The shared borrow is still in use at the print call, so the compiler will not allow an exclusive borrow in between. Print before trimming or deliberately take an owned copy if you need the original later.

## Checkpoint

[Browse chapter-04 on GitHub](https://github.com/dalehurley/laravel-rust-crm/tree/chapter-04). [Compare with chapter 03](https://github.com/dalehurley/laravel-rust-crm/compare/chapter-03...chapter-04).

Next chapter: [05 · Errors, traits and async](/series/laravel-rust-for-php-developers/chapters/05-errors-traits-and-async/).
