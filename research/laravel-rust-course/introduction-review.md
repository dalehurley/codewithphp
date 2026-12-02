# Laravel Rust course introduction review

## Research and editorial choices

- The overview starts with a problem the reader can picture and explains who the course is for before offering the first chapter. Supporting links come after the chapter list. Google’s technical writing course recommends establishing scope and prerequisites and giving readers enough structure to navigate a longer work. [Organizing large documents](https://developers.google.com/tech-writing/two/large-docs)
- The first link starts the course. Readers who skim can also see how the work changes across the three parts of the series. Morkes and Nielsen measured web usability with tasks and observed readers scanning headings and opening sentences. The comparison below measures where the material appears on these pages. [Study of web writing and usability](https://www.nngroup.com/articles/concise-scannable-and-objective-how-to-write-for-the-web/)
- Chapter 1 follows a single contact-feed request to explain the framework. Chapter 2 gives the learner a working route to build. That progression uses explanation to make the topic intelligible and a tutorial to teach through a concrete action. [Diátaxis on explanation](https://diataxis.fr/explanation/) · [Diátaxis on tutorials](https://diataxis.fr/tutorials/)
- Chapter 1 shows a response from a real course fixture before asking the reader to reason about a related case. The answers open on demand on the website and follow the questions in Pages. The What Works Clearinghouse identifies worked examples followed by problem solving and links between concrete and abstract representations as practices with moderate evidence. [Organizing Instruction and Study to Improve Student Learning](https://ies.ed.gov/ncee/WWC/PracticeGuide/1/Published)

## Before and after

The baseline was frozen before editing from the generated site at commit `7bb1eb7b42d5fe95120c88ab7e58148fbb816d67`. The revised measurement below is from commit `cfaa97277d7a80441d5375431fd317c00181c6bb`, before the later change to the CLI setup. Both versions were measured from Astro’s generated lesson bodies. Counts exclude site navigation, heading permalinks, code blocks and code-copy controls. A word is a word-like segment from Node’s English (Australia) `Intl.Segmenter`.

| Reader task or content measure | Before | After |
| --- | --- | --- |
| Find the first link to Chapter 1 | 157 words and 4 preceding links | 92 words and 0 preceding links, 41% fewer words before the link |
| See the contact-feed request and its result | Prose description | Exact request after 97 words, followed by the two fixture names |
| Try the exercise before revealing the answers on the website | Answer displayed in the lesson | Answers closed by default and available after both questions |
| Read Chapter 1 | 1,320 words | 1,046 words, 21% fewer |
| Reach every chapter from the overview | 14 chapter destinations | 14 chapter destinations |
| Continue from Chapter 1 to Chapter 2 | Direct link | Direct link |

I followed the overview’s start link in the browser, opened and closed the Chapter 1 answers with Enter, then followed the link to Chapter 2. Those checks passed. The Astro build and site link checks passed as well.

To check the example itself, I reran `cargo test --locked --test contact_feed` from the pinned `chapter-12` commit `0f714a1b208b3c1df21aeefc12179dcbad84d756`. The test passed. It asserts a 401 for a guest asking for JSON, two contacts sorted as Ada then Zoe for the North workspace, and the absence of the workspace ID from the first returned contact. The introductory JSON shows only the two names. [Test at the Chapter 12 checkpoint](https://github.com/dalehurley/laravel-rust-crm/blob/chapter-12/tests/contact_feed.rs)

These measurements establish changes in the actual pages and check the teaching example. Measuring reader preference, task time or retention would require a study with learners.

## Reproduce the comparison

Build the two commits above into separate output directories using each revision’s lockfile. Run the measurement script from the course repository with Node 24 and the installed dependencies.

```sh
node research/laravel-rust-course/measure-introduction.mjs /path/to/baseline/dist /path/to/revised/dist
```

The script prints both sets of counts and checks the revised page against the acceptance criteria. The link to Chapter 1 appears within 120 words and at least 35% earlier by word count. The exact request appears within 180 words. The script also checks the fixture names, collapsed answers and all chapter destinations.

Baseline output SHA-256 values for the captured run are `716f8c11576a30fc0b4e40b357924329017b8a5416887e6fb822c415d5e2d16b` for the overview and `079407cf3926e267031c627be98e525bc75e856d4ea9b06a704b631e4a67f77a` for Chapter 1. Rebuilding can change generated assets or metadata.
