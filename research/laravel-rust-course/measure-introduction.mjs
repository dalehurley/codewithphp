import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { parse } from "node-html-parser";

const [beforeDir, afterDir] = process.argv.slice(2);
assert(beforeDir && afterDir, "Pass the before and after Astro output directories.");

const series = "/series/laravel-rust-for-php-developers/";
const firstChapter = series + "chapters/01-why-laravel-rust/";
const quickStart = series + "chapters/02-quick-start/";
const segmenter = new Intl.Segmenter("en-AU", { granularity: "word" });
const countWords = (text) => [...segmenter.segment(text)].filter((word) => word.isWordLike).length;

function article(directory, path) {
  const html = parse(readFileSync(join(directory, path, "index.html"), "utf8"));
  const content = html.querySelector(".sl-markdown-content");
  assert(content, "Missing lesson body in " + path);
  for (const link of content.querySelectorAll(".sl-anchor-link")) link.remove();
  for (const controls of content.querySelectorAll(".copy")) controls.remove();
  return content;
}

function measure(directory) {
  const overview = article(directory, series);
  const chapter = article(directory, firstChapter);
  const start = overview.querySelector(`a[href="${firstChapter}"]`);
  assert(start, "The overview must link to Chapter 1.");
  const overviewMarkup = overview.innerHTML;
  const proseBeforeStart = parse(overviewMarkup.slice(0, overviewMarkup.indexOf(start.outerHTML)));
  const request = "GET /crm/contacts.json?page=1";
  const example = chapter.querySelector("pre[data-language=json]");
  const code = example && parse(example.innerHTML).querySelector("code");
  const shownNames = code ? JSON.parse(code.text).data.map(({ name }) => name) : [];
  for (const block of chapter.querySelectorAll("pre")) block.remove();
  const chapterText = chapter.structuredText;
  const requestAt = chapterText.indexOf(request);
  const answers = chapter.querySelector("details");
  const firstLink = overview.querySelector("a[href]");

  return {
    overviewWordsBeforeChapterOne: countWords(proseBeforeStart.structuredText),
    overviewLinksBeforeChapterOne: proseBeforeStart.querySelectorAll("a[href]").length,
    overviewFirstContentLinkStartsCourse: firstLink === start,
    chapterWords: countWords(chapterText),
    chapterWordsBeforeExactFeedRequest: requestAt < 0 ? null : countWords(chapterText.slice(0, requestAt)),
    chapterShowsFixtureNames: shownNames,
    chapterAnswersCollapsedOnLoad: Boolean(answers && answers.querySelector("summary") && !answers.hasAttribute("open")),
    chapterLinksToQuickStart: Boolean(chapter.querySelector(`a[href="${quickStart}"]`)),
    linkedChapters: new Set(overview.querySelectorAll(`a[href^="${series}chapters/"]`).map((a) => a.getAttribute("href"))).size,
  };
}

const before = measure(beforeDir);
const after = measure(afterDir);
console.log(JSON.stringify({ before, after }, null, 2));

assert(after.overviewWordsBeforeChapterOne <= 120);
assert(after.overviewWordsBeforeChapterOne <= before.overviewWordsBeforeChapterOne * 0.65);
assert(after.overviewFirstContentLinkStartsCourse);
assert(after.chapterWordsBeforeExactFeedRequest !== null && after.chapterWordsBeforeExactFeedRequest <= 180);
assert.deepEqual(after.chapterShowsFixtureNames, ["Ada", "Zoe"]);
assert(after.chapterAnswersCollapsedOnLoad);
assert(after.chapterLinksToQuickStart);
assert.equal(after.linkedChapters, 14);
