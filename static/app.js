// Section order + headings mirror app/schema.py on the server.
const SECTIONS = [
  { key: "executiveSummary", heading: "Executive Summary", type: "paragraph" },
  { key: "discussion", heading: "Discussion", type: "bullets" },
  { key: "decisions", heading: "Decisions Made", type: "bullets" },
  { key: "actionItems", heading: "Action Items", type: "actions" },
  { key: "nextSteps", heading: "Next Steps", type: "bullets" },
  { key: "upcomingEvents", heading: "Upcoming Meetings & Deadlines", type: "events" },
  { key: "concerns", heading: "Concerns", type: "bullets" },
  { key: "clarifications", heading: "Items Requiring Clarification", type: "bullets" },
];

const $ = (id) => document.getElementById(id);
const notesInput = $("notesInput");
const generateBtn = $("generateBtn");
const exportsBar = $("exports");
const page = $("page");

let currentDoc = null;

generateBtn.addEventListener("click", generate);
$("docxBtn").addEventListener("click", () => exportDoc("docx"));
$("pdfBtn").addEventListener("click", () => exportDoc("pdf"));
$("sampleBtn").addEventListener("click", loadSample);

async function generate() {
  const notes = notesInput.value.trim();
  if (!notes) return toast("Paste some notes first.", true);

  setLoading(true);
  try {
    const res = await fetch("/api/transform", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        notes,
        docType: $("docType").value,
        audience: $("audience").value,
        tone: $("tone").value,
      }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Something went wrong.");

    currentDoc = data.document;
    render(currentDoc);
    exportsBar.hidden = false;
    toast("Document ready.");
  } catch (err) {
    toast(err.message, true);
  } finally {
    setLoading(false);
  }
}

async function exportDoc(kind) {
  if (!currentDoc) return;
  try {
    const res = await fetch(`/api/export/${kind}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ document: currentDoc }),
    });
    if (!res.ok) throw new Error(`Couldn't export ${kind.toUpperCase()}.`);
    const blob = await res.blob();
    const name = (currentDoc.title || "meeting-notes")
      .replace(/[^\w\d\- ]+/g, "").trim().replace(/\s+/g, "-") || "meeting-notes";
    downloadBlob(blob, `${name}.${kind}`);
  } catch (err) {
    toast(err.message, true);
  }
}

function render(doc) {
  const parts = [`<h1>${esc(doc.title || "Meeting Notes")}</h1>`];
  if (doc.date) parts.push(`<p class="doc-date">${esc(doc.date)}</p>`);

  for (const s of SECTIONS) {
    const value = doc[s.key];
    if (isEmpty(s, value)) continue;
    parts.push(`<h2>${esc(s.heading)}</h2>`);

    if (s.type === "paragraph") {
      for (const para of String(value).split(/\n{2,}/)) parts.push(`<p>${esc(para)}</p>`);
    } else if (s.type === "actions") {
      parts.push("<ul>" + value.map((a) => {
        const owner = a.owner ? ` <span class="owner">— ${esc(a.owner)}</span>` : "";
        const due = a.due ? ` <span class="due">(due ${esc(a.due)})</span>` : "";
        return `<li>${esc(a.task)}${owner}${due}</li>`;
      }).join("") + "</ul>");
    } else if (s.type === "events") {
      parts.push("<ul>" + value.map((e) =>
        `<li>${esc(e.event)}${e.date ? ` <span class="owner">— ${esc(e.date)}</span>` : ""}</li>`
      ).join("") + "</ul>");
    } else {
      parts.push("<ul>" + value.map((p) => `<li>${esc(p)}</li>`).join("") + "</ul>");
    }
  }
  page.innerHTML = parts.join("");
}

function isEmpty(section, value) {
  if (section.type === "paragraph") return !value || !String(value).trim();
  return !Array.isArray(value) || value.length === 0;
}

function setLoading(on) {
  generateBtn.disabled = on;
  generateBtn.innerHTML = on ? '<span class="spinner"></span>Generating…' : "Generate document";
}

let toastTimer;
function toast(msg, isError = false) {
  const el = $("status");
  el.textContent = msg;
  el.className = "status" + (isError ? " status--error" : "");
  el.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => (el.hidden = true), 3400);
}

function downloadBlob(blob, filename) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url; a.download = filename;
  document.body.appendChild(a); a.click(); a.remove();
  URL.revokeObjectURL(url);
}

function esc(s) {
  return String(s).replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function loadSample() {
  notesInput.value = `Kickoff for the website redesign, May 14 2026. Present: Huda, Omar, Layla.

Omar showed the current analytics - bounce rate is 62%, mostly on mobile. Everyone agreed mobile is priority #1.

Decided to go with a 3-week design sprint. Layla will own the wireframes, due May 28. Huda takes the content audit, needs it done before the wireframes so by May 24.

Budget approved at SAR 40,000 for the first phase.

Concern from Omar: the current CMS might not support the new layout, needs checking with IT.

Next review meeting June 4. Also need to confirm whether the old blog posts get migrated - nobody was sure, ask marketing.`;
  notesInput.focus();
}
