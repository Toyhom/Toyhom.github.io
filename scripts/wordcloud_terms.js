/* Build-time tokenizer. Counts only publication titles and abstracts. */
(function () {
  "use strict";
  var stopwords = new Set(("a an and are as at be been being but by can could did do does doing each either " +
    "for from had has have having he her here hers him his how i if in into is it its itself " +
    "may might more most much must my no nor not of on once only or other our ours out over own " +
    "same she should so some such than that the their theirs them themselves then there these they " +
    "this those through to too under until up us very was we were what when where which while who " +
    "why will with within without would you your also across both et al via using use used uses " +
    "paper propose proposed presents present introduce introduces show shows demonstrate demonstrates " +
    "results experimental experiments existing novel approach method methods framework based however " +
    "further specifically first well significantly effective effectively various new achieve achieves " +
    "compared including address work https http www com github org code available " +
    "one two three four five six seven eight nine ten often like unlike many several " +
    "high higher highest low lower lowest large larger small smaller fine level levels " +
    "improve improves improved improving enhance enhances enhanced enhancing " +
    "extensive extensively performance quality significant significantly substantial " +
    "advance advances advancement advancements recent recently current currently " +
    "better best good great overall general generally specific specifically particular " +
    "provide provides provided providing enable enables enabled enabling " +
    "obtain obtains obtained employ employs employed lead leads leading " +
    "result resulting thus therefore furthermore consequently moreover nevertheless " +
    "important crucial key different multiple various respective respectively " +
    "via toward towards among amongst beyond within without become becomes " +
    "playing driven multi").split(/\s+/));
  var plurals = {
    agents: "agent", models: "model", llms: "llm", roles: "role", characters: "character",
    personas: "persona", dialogues: "dialogue", systems: "system", responses: "response",
    tasks: "task", prompts: "prompt", queries: "query", rewards: "reward", emotions: "emotion",
    capabilities: "capability", descriptions: "description", interactions: "interaction",
    benchmarks: "benchmark", datasets: "dataset", attacks: "attack", preferences: "preference",
    histories: "history", variables: "variable", representations: "representation",
    hallucinations: "hallucination", constraints: "constraint", languages: "language"
  };

  function frequencies(papers) {
    var counts = Object.create(null);
    papers.forEach(function (paper) {
      // Do not count URLs, markup, curated keywords, authors, or venues.
      var corpus = [paper.title, paper.abstract].filter(Boolean).join(" ")
        .replace(/https?:\/\/\S+/gi, " ").replace(/<[^>]*>/g, " ").toLowerCase();
      (corpus.match(/[a-z]+(?:'[a-z]+)?/g) || []).forEach(function (token) {
        token = token.replace(/'s$/, "");
        token = plurals[token] || token;
        if (token.length < 3 || stopwords.has(token)) return;
        counts[token] = (counts[token] || 0) + 1;
      });
    });
    return Object.keys(counts).map(function (term) { return { term: term, count: counts[term] }; })
      .sort(function (a, b) { return b.count - a.count || a.term.localeCompare(b.term); });
  }

  module.exports = { frequencies: frequencies };
})();
