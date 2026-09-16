/* No network requests or third-party runtime: the corpus comes from Jekyll data. */
(function (root) {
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
    "compared including address work https http www com github org code available").split(/\s+/));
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

  // Deterministic spiral packing with measured boxes; no random, hand-positioned words.
  function layout(terms, width, height, measure, scale) {
    scale = scale || 1;
    var placed = [];
    var maximum = terms.length ? terms[0].count : 1;
    terms.slice(0, 60).forEach(function (term, index) {
      var size = (12 + 52 * Math.sqrt(term.count / maximum)) * scale;
      // A single long word must fit even in the narrow layout.
      size = Math.min(size, size * (width - 28) / Math.max(1, measure(term.term, size)));
      var w = measure(term.term, size) + 10, h = size * 1.18 + 6;
      for (var step = 0; step < 4500; step++) {
        var angle = step * 0.14 + index * 0.5;
        var radius = step * 0.14;
        var x = width / 2 + Math.cos(angle) * radius * width / height - w / 2;
        var y = height / 2 + Math.sin(angle) * radius - h / 2;
        if (x < 8 || y < 8 || x + w > width - 8 || y + h > height - 8) continue;
        if (placed.some(function (p) { return x < p.x + p.w && x + w > p.x && y < p.y + p.h && y + h > p.y; })) continue;
        placed.push({ term: term.term, count: term.count, size: size, x: x, y: y, w: w, h: h });
        break;
      }
    });
    // Retry the whole layout at a smaller scale instead of dropping frequent terms.
    if (placed.length < Math.min(60, terms.length) && scale > 0.45) {
      return layout(terms, width, height, measure, scale * 0.9);
    }
    return placed;
  }

  if (typeof module !== "undefined" && module.exports) module.exports = { frequencies: frequencies, layout: layout };
  if (!root.document) return;
  var ns = "http://www.w3.org/2000/svg";
  function svgElement(name, attributes, text) {
    var element = document.createElementNS(ns, name);
    Object.keys(attributes || {}).forEach(function (key) { element.setAttribute(key, attributes[key]); });
    if (text !== undefined) element.textContent = text;
    return element;
  }
  document.querySelectorAll(".research-wordcloud").forEach(function (figure) {
    if (figure.dataset.ready) return;
    figure.dataset.ready = "true";
    var zh = figure.dataset.lang === "zh";
    var papers = JSON.parse(figure.querySelector(".research-wordcloud__data").textContent);
    var terms = frequencies(papers);
    var missing = papers.filter(function (paper) { return !String(paper.abstract || "").trim(); });
    var status = figure.querySelector(".research-wordcloud__status");
    status.textContent = zh
      ? papers.length + " 篇论文 · " + (papers.length - missing.length) + " 篇含摘要 · 标题与摘要自动统计"
      : papers.length + " publications · " + (papers.length - missing.length) + " abstracts · Titles + abstracts";
    if (missing.length) status.textContent += (zh ? "。待补摘要：" : ". Abstract pending: ") + missing.map(function (p) { return p.title; }).join("; ");
    var tbody = figure.querySelector("tbody");
    terms.forEach(function (term) {
      var row = document.createElement("tr");
      [term.term, term.count].forEach(function (value) { var td = document.createElement("td"); td.textContent = value; row.appendChild(td); });
      tbody.appendChild(row);
    });
    var stage = figure.querySelector(".research-wordcloud__stage");
    var context = document.createElement("canvas").getContext("2d");
    if (!context) return;
    function measure(term, size) { context.font = "600 " + size + "px Arial"; return context.measureText(term).width; }
    var lastWidth = 0;
    function render() {
      var width = Math.round(stage.clientWidth);
      if (!width || width === lastWidth) return;
      lastWidth = width;
      var narrow = width < 480;
      var w = narrow ? 480 : 900, h = narrow ? 660 : 470;
      var words = layout(terms, w, h, measure);
      var svg = svgElement("svg", { viewBox: "0 0 " + w + " " + h, role: "img",
        "aria-label": zh ? "论文标题与摘要词频云图" : "Word cloud of publication titles and abstracts" });
      svg.appendChild(svgElement("title", {}, zh ? "研究词云" : "Research word cloud"));
      svg.appendChild(svgElement("desc", {}, terms.slice(0, 10).map(function (t) { return t.term + ": " + t.count; }).join(", ")));
      var colors = ["#236b72", "#355e87", "#45836b", "#665486", "#986444"];
      words.forEach(function (word, index) {
        var text = svgElement("text", { x: word.x + word.w / 2, y: word.y + word.h / 2,
          "text-anchor": "middle", "dominant-baseline": "central", "font-family": "Arial, sans-serif",
          "font-weight": "600", "font-size": word.size, fill: colors[index % colors.length] }, word.term);
        text.appendChild(svgElement("title", {}, word.term + ": " + word.count + (zh ? " 次" : " occurrences")));
        svg.appendChild(text);
      });
      if (!terms.length) svg.appendChild(svgElement("text", { x: w / 2, y: h / 2, "text-anchor": "middle" }, zh ? "暂无可统计文本" : "No publication text yet"));
      stage.replaceChildren(svg);
    }
    render();
    if (root.ResizeObserver) new ResizeObserver(render).observe(stage);
    else root.addEventListener("resize", render);
  });
})(typeof window !== "undefined" ? window : globalThis);
