"use strict";
const assert = require("node:assert/strict");
const { frequencies } = require("./wordcloud_terms.js");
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
assert.deepEqual(frequencies([{ title: "three high often like fine improving enhancing extensive performance" }]), []);
console.log("Title/abstract frequency counts and edge cases passed.");
