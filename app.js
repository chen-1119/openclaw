const stopWords = new Set([
  "about",
  "above",
  "after",
  "again",
  "against",
  "also",
  "and",
  "are",
  "because",
  "been",
  "being",
  "between",
  "both",
  "can",
  "did",
  "does",
  "for",
  "from",
  "have",
  "into",
  "job",
  "more",
  "must",
  "our",
  "per",
  "role",
  "that",
  "the",
  "their",
  "this",
  "through",
  "will",
  "with",
  "work",
  "you",
  "your",
]);

const exampleResume = `Product Marketing Manager

Summary
Marketing manager with 5 years of experience launching B2B software campaigns, building sales enablement, and improving lead quality.

Experience
Product Marketing Manager, NovaCRM
- Led positioning for two SaaS launches and increased trial-to-paid conversion by 18%.
- Created landing pages, email sequences, and sales collateral for mid-market buyers.
- Partnered with sales and customer success to document customer pain points.

Skills
Positioning, lifecycle email, analytics, customer interviews, copywriting, HubSpot, Google Analytics

Education
BA Communication, State University`;

const exampleJob = `We are hiring a Senior Product Marketing Manager for a B2B SaaS platform. The role owns go-to-market strategy, positioning, messaging, sales enablement, competitive research, launch planning, customer interviews, pricing insights, and conversion optimization. Experience with HubSpot, analytics, lifecycle campaigns, and cross-functional work with sales and product teams is required.`;

const validationStoreKey = "matchproof-validation-events";

function tokenize(text) {
  return text
    .toLowerCase()
    .replace(/[^a-z0-9+\s-]/g, " ")
    .split(/\s+/)
    .map((word) => word.replace(/^-+|-+$/g, ""))
    .filter((word) => word.length > 2 && !stopWords.has(word));
}

function extractKeywords(text) {
  const words = tokenize(text);
  const counts = new Map();
  for (const word of words) {
    counts.set(word, (counts.get(word) ?? 0) + 1);
  }
  for (let index = 0; index < words.length - 1; index += 1) {
    const phrase = `${words[index]} ${words[index + 1]}`;
    if (!phrase.split(" ").some((word) => stopWords.has(word))) {
      counts.set(phrase, (counts.get(phrase) ?? 0) + 1.7);
    }
  }
  return [...counts.entries()]
    .sort((a, b) => b[1] - a[1])
    .slice(0, 22)
    .map(([keyword]) => keyword);
}

function hasAny(text, patterns) {
  return patterns.some((pattern) => pattern.test(text));
}

function analyzeResume(resume, job) {
  const normalizedResume = resume.toLowerCase();
  const resumeWords = new Set(tokenize(resume));
  const keywords = extractKeywords(job);
  const matched = keywords.filter((keyword) => {
    if (keyword.includes(" ")) {
      return normalizedResume.includes(keyword);
    }
    return resumeWords.has(keyword);
  });
  const missing = keywords.filter((keyword) => !matched.includes(keyword)).slice(0, 10);

  const sectionChecks = [
    hasAny(normalizedResume, [/experience/, /employment/, /work history/]),
    hasAny(normalizedResume, [/skills/, /tools/, /technologies/]),
    hasAny(normalizedResume, [/education/, /certification/, /degree/]),
    hasAny(normalizedResume, [/summary/, /profile/, /headline/]),
  ];
  const sectionScore = sectionChecks.filter(Boolean).length * 5;
  const matchRate = keywords.length ? matched.length / keywords.length : 0;
  const hasNumbers = /\b\d+[%+x]?\b/.test(resume);
  const denseParagraphs = resume.split(/\n{2,}/).filter((block) => block.split(/\s+/).length > 85).length;
  const tooShort = tokenize(resume).length < 120;
  const riskPenalty = denseParagraphs * 4 + (tooShort ? 10 : 0);
  const score = Math.max(
    12,
    Math.min(98, Math.round(30 + matchRate * 45 + sectionScore + (hasNumbers ? 10 : 0) - riskPenalty)),
  );

  return {
    score,
    matched,
    missing,
    risks: {
      denseParagraphs,
      tooShort,
      hasNumbers,
      sectionCount: sectionChecks.filter(Boolean).length,
    },
  };
}

function readEvents() {
  try {
    return JSON.parse(window.localStorage.getItem(validationStoreKey) || "[]");
  } catch {
    return [];
  }
}

function writeEvents(events) {
  window.localStorage.setItem(validationStoreKey, JSON.stringify(events.slice(-200)));
}

function trackEvent(type, payload = {}) {
  const events = readEvents();
  events.push({
    type,
    payload,
    createdAt: new Date().toISOString(),
    page: window.location.pathname || "/",
  });
  writeEvents(events);
  renderMetrics();
}

function metricCount(events, type) {
  return events.filter((event) => event.type === type).length;
}

function renderMetrics() {
  const events = readEvents();
  const analyses = document.querySelector("#metric-analyses");
  const exportIntents = document.querySelector("#metric-export-intents");
  const summaryCopies = document.querySelector("#metric-summary-copies");
  const waitlist = document.querySelector("#metric-waitlist");
  if (!analyses || !exportIntents || !summaryCopies || !waitlist) return;
  analyses.textContent = String(metricCount(events, "analysis"));
  exportIntents.textContent = String(metricCount(events, "export_intent"));
  summaryCopies.textContent = String(metricCount(events, "summary_copy"));
  waitlist.textContent = String(metricCount(events, "waitlist_intent"));
}

function scoreLabel(score) {
  if (score >= 82) return "Strong match";
  if (score >= 65) return "Promising match";
  if (score >= 48) return "Needs targeted edits";
  return "High risk for this role";
}

function buildSuggestions(result) {
  const topMissing = result.missing.slice(0, 4);
  const suggestions = [];
  if (topMissing.length) {
    suggestions.push(`Add truthful references to ${topMissing.join(", ")} in your summary or skills section.`);
  }
  if (!result.risks.hasNumbers) {
    suggestions.push("Add measurable outcomes to two bullets, such as conversion lift, revenue, time saved, or volume handled.");
  }
  if (result.risks.sectionCount < 4) {
    suggestions.push("Use clear headings for Summary, Experience, Skills, and Education so parsers can separate the resume.");
  }
  if (result.risks.denseParagraphs > 0) {
    suggestions.push("Break long paragraphs into concise bullets so recruiter and ATS scans are easier.");
  }
  suggestions.push("Rewrite one experience bullet with the employer's exact role language when it matches your real work.");
  return suggestions.slice(0, 4);
}

function riskLabel(result) {
  if (result.risks.tooShort || result.risks.sectionCount < 3) return "High";
  if (result.risks.denseParagraphs > 0 || !result.risks.hasNumbers) return "Medium";
  return "Low";
}

function buildActionPlan(result) {
  const items = [];
  const topMissing = result.missing.slice(0, 3);
  if (topMissing.length) {
    items.push(`Add the top missing terms where truthful: ${topMissing.join(", ")}.`);
  }
  if (!result.risks.hasNumbers) {
    items.push("Add one measurable result to the most relevant experience bullet.");
  }
  if (result.risks.sectionCount < 4) {
    items.push("Add clear Summary, Experience, Skills, and Education headings before applying.");
  }
  if (result.risks.denseParagraphs > 0) {
    items.push("Split dense paragraphs into short bullets so scanning software can parse them cleanly.");
  }
  items.push("Move the target role title and strongest truthful match into the top summary.");
  items.push("Reorder the skills section so matched tools and missing priority terms are easy to scan.");
  items.push("Re-run the checker after edits and aim for a stronger score before submitting.");
  return items.slice(0, 5);
}

function buildShareableSummary(result) {
  const lines = [
    "MatchProof Resume free ATS summary",
    `Score: ${result.score} (${scoreLabel(result.score)})`,
    `Matched terms: ${result.matched.length}`,
    `Priority gaps: ${result.missing.slice(0, 6).join(", ") || "No major gaps detected"}`,
    `Parser risk: ${riskLabel(result)}`,
    "",
    "Next edits:",
    ...buildActionPlan(result).map((item, index) => `${index + 1}. ${item}`),
    "",
    "Paid boundary: export, saved history, and full job-specific rewrite pack.",
  ];
  return lines.join("\n");
}

let latestResult = null;

function renderResult(result) {
  const scoreRing = document.querySelector("#score-ring");
  const scoreValue = document.querySelector("#score-value");
  const resultTitle = document.querySelector("#result-title");
  const resultSummary = document.querySelector("#result-summary");
  const missingKeywords = document.querySelector("#missing-keywords");
  const suggestions = document.querySelector("#suggestions");
  const matchedCount = document.querySelector("#matched-count");
  const gapCount = document.querySelector("#gap-count");
  const riskLevel = document.querySelector("#risk-level");
  const actionPlan = document.querySelector("#action-plan");

  latestResult = result;
  scoreRing.style.setProperty("--score", result.score);
  scoreValue.textContent = String(result.score);
  resultTitle.textContent = scoreLabel(result.score);
  resultSummary.textContent = `${result.matched.length} important job terms appear in the resume. Review the missing terms before applying.`;

  missingKeywords.replaceChildren(
    ...(result.missing.length
      ? result.missing.map((keyword) => {
          const node = document.createElement("span");
          node.textContent = keyword;
          return node;
        })
      : [document.createElement("span")]),
  );
  if (!result.missing.length) {
    missingKeywords.firstElementChild.textContent = "No major gaps detected";
  }

  suggestions.replaceChildren(
    ...buildSuggestions(result).map((text) => {
      const item = document.createElement("li");
      item.textContent = text;
      return item;
    }),
  );

  matchedCount.textContent = String(result.matched.length);
  gapCount.textContent = String(result.missing.length);
  riskLevel.textContent = riskLabel(result);
  actionPlan.replaceChildren(
    ...buildActionPlan(result).map((text) => {
      const item = document.createElement("li");
      item.textContent = text;
      return item;
    }),
  );
}

function showMessage(message) {
  const lockedMessage = document.querySelector("#locked-message");
  lockedMessage.textContent = message;
  window.setTimeout(() => {
    lockedMessage.textContent = "Paid feature: rewrite pack, history, and export.";
  }, 2600);
}

const form = document.querySelector("#checker-form");
if (form) {
  const resumeInput = document.querySelector("#resume-text");
  const jobInput = document.querySelector("#job-text");

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const resume = resumeInput.value.trim();
    const job = jobInput.value.trim();
    if (!resume || !job) {
      showMessage("Paste both a resume and a job description before analyzing.");
      return;
    }
    const result = analyzeResume(resume, job);
    renderResult(result);
    trackEvent("analysis", {
      score: result.score,
      missingKeywordCount: result.missing.length,
      matchedKeywordCount: result.matched.length,
      resumeLength: resume.length,
      jobLength: job.length,
    });
  });

  document.querySelector("#example-button").addEventListener("click", () => {
    resumeInput.value = exampleResume;
    jobInput.value = exampleJob;
    const result = analyzeResume(exampleResume, exampleJob);
    renderResult(result);
    trackEvent("example_loaded", { score: result.score });
  });

  document.querySelector("#clear-button").addEventListener("click", () => {
    resumeInput.value = "";
    jobInput.value = "";
    latestResult = null;
    document.querySelector("#score-ring").style.setProperty("--score", 0);
    document.querySelector("#score-value").textContent = "--";
    document.querySelector("#result-title").textContent = "Paste both inputs to start.";
    document.querySelector("#result-summary").textContent =
      "The free result appears here before any signup or payment gate.";
    document.querySelector("#missing-keywords").innerHTML = "<span>Waiting for job description</span>";
    document.querySelector("#matched-count").textContent = "--";
    document.querySelector("#gap-count").textContent = "--";
    document.querySelector("#risk-level").textContent = "--";
    document.querySelector("#action-plan").innerHTML =
      "<li>Run the checker to generate a ten-minute edit plan.</li><li>Keep the score free; upgrade only when you need export, history, or full rewrites.</li>";
  });

  document.querySelector("#export-button").addEventListener("click", () => {
    trackEvent("export_intent", {
      currentScore: document.querySelector("#score-value").textContent || "",
    });
    showMessage("Export is the first paid feature. Keep score and suggestions free.");
  });

  document.querySelector("#copy-summary-button").addEventListener("click", async () => {
    if (!latestResult) {
      showMessage("Run an analysis before copying the free summary.");
      return;
    }
    const summary = buildShareableSummary(latestResult);
    try {
      await navigator.clipboard.writeText(summary);
      showMessage("Free summary copied. Full PDF/export remains the paid feature.");
    } catch {
      showMessage("Copy failed in this browser. Select the free plan text manually.");
    }
    trackEvent("summary_copy", {
      score: latestResult.score,
      missingKeywordCount: latestResult.missing.length,
      matchedKeywordCount: latestResult.matched.length,
      parserRisk: riskLabel(latestResult),
    });
  });
}

const waitlistForm = document.querySelector("#waitlist-form");
if (waitlistForm) {
  waitlistForm.addEventListener("submit", (event) => {
    event.preventDefault();
    const email = document.querySelector("#waitlist-email").value.trim();
    const need = document.querySelector("#waitlist-need").value;
    const note = document.querySelector("#waitlist-note");
    trackEvent("waitlist_intent", {
      emailDomain: email.includes("@") ? email.split("@").pop().toLowerCase() : "",
      need,
    });
    note.textContent = "Intent logged privately in this browser. Download the validation log before handoff.";
    waitlistForm.reset();
  });
}

const downloadLogButton = document.querySelector("#download-log-button");
if (downloadLogButton) {
  downloadLogButton.addEventListener("click", () => {
    const blob = new Blob([JSON.stringify(readEvents(), null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `matchproof-validation-${new Date().toISOString().slice(0, 10)}.json`;
    document.body.append(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
  });
}

renderMetrics();
