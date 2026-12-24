import { test } from "node:test";
import assert from "node:assert/strict";
import { formatAnswer, displaySources } from "./presentation.js";

test("legacy HTML breaks in Markdown tables become readable separators", () => {
  assert.equal(formatAnswer("| A | One \\<br>Two <BR/>Three |"), "| A | One; Two; Three |");
});

test("normal paragraphs and fenced code stay unchanged", () => {
  const value = "Paragraph <br> example\n~~~html\n| <br> |\n~~~";
  assert.equal(formatAnswer(value), value);
});

test("sources retain retrieval order and show missing labels honestly", () => {
  assert.deepEqual(displaySources([{section: " Project ", source: "profile.md"}, null]), [
    {number: 1, section: "Project", file: "profile.md"},
    {number: 2, section: "Section unavailable", file: "File unavailable"},
  ]);
  assert.deepEqual(displaySources(undefined), []);
});
