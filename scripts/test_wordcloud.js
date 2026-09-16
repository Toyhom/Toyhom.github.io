"use strict";
const assert = require("node:assert/strict");
const { frequencies, layout } = require("../assets/js/research-wordcloud.js");
const sample = [
  { title: "Agents and Roles", abstract: "An agent's roles, role and models.", keywords: ["ignored"] },
  { title: "Models", abstract: null, category: "preprint" }
];
const counts = Object.fromEntries(frequencies(sample).map(x => [x.term, x.count]));
assert.deepEqual(counts, { role: 3, agent: 2, model: 2 });
assert.deepEqual(frequencies([]), []);
assert.deepEqual(frequencies([{ title: null, abstract: null }]), []);
assert.equal(frequencies([{ title: "Reasoning", abstract: "reasoning" }])[0].count, 2);
assert(!frequencies([{ abstract: "https://example.com/hiddenword <b>agents</b>" }]).some(x => x.term === "hiddenword"));
const terms = Array.from({ length: 60 }, (_, i) => ({ term: "testword" + i, count: 65 - i }));
for (const [width, height] of [[900, 470], [480, 660]]) {
  const measure = (term, size) => term.length * size * 0.55;
  const words = layout(terms, width, height, measure);
  assert(words.length >= 35, "Cloud should retain a useful number of terms");
  assert.deepEqual(words, layout(terms, width, height, measure));
  words.forEach((a, i) => {
    assert(a.x >= 0 && a.y >= 0 && a.x + a.w <= width && a.y + a.h <= height);
    words.slice(i + 1).forEach(b => {
      assert(!(a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y), "No overlapping words");
    });
  });
}
console.log("Word-cloud counts, edge cases, deterministic layout, bounds and collision tests passed.");
