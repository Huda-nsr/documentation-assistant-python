"""Single source of truth for the structured document.

The server, the browser UI, and both exporters all rely on this section list,
so the order and headings stay identical everywhere.

`kind` tells the renderers how to draw each section:
    - "paragraph": a block of prose (str)
    - "bullets":   a list of points (list[str])
    - "actions":   action items with owner/due (list[dict])
    - "events":    dated items (list[dict])
"""

SECTIONS = [
    {"key": "executiveSummary", "heading": "Executive Summary", "kind": "paragraph"},
    {"key": "discussion", "heading": "Discussion", "kind": "bullets"},
    {"key": "decisions", "heading": "Decisions Made", "kind": "bullets"},
    {"key": "actionItems", "heading": "Action Items", "kind": "actions"},
    {"key": "nextSteps", "heading": "Next Steps", "kind": "bullets"},
    {"key": "upcomingEvents", "heading": "Upcoming Meetings & Deadlines", "kind": "events"},
    {"key": "concerns", "heading": "Concerns", "kind": "bullets"},
    {"key": "clarifications", "heading": "Items Requiring Clarification", "kind": "bullets"},
]


def _as_str_list(value):
    if isinstance(value, list):
        return [str(v).strip() for v in value if str(v).strip()]
    if isinstance(value, str) and value.strip():
        return [line.lstrip("-*• ").strip() for line in value.splitlines() if line.strip()]
    return []


def normalize_document(raw: dict) -> dict:
    """Coerce whatever the model returns into the shape each section expects."""
    raw = raw or {}
    title = raw.get("title")
    doc = {
        "title": title.strip() if isinstance(title, str) and title.strip() else "Meeting Notes",
        "date": str(raw.get("date", "")).strip(),
    }

    for section in SECTIONS:
        key, kind = section["key"], section["kind"]
        value = raw.get(key)

        if kind == "paragraph":
            doc[key] = "\n\n".join(value) if isinstance(value, list) else str(value or "").strip()

        elif kind == "bullets":
            doc[key] = _as_str_list(value)

        elif kind == "actions":
            items = []
            for item in value if isinstance(value, list) else []:
                if isinstance(item, str):
                    items.append({"task": item.strip(), "owner": "", "due": ""})
                elif isinstance(item, dict):
                    task = str(item.get("task") or item.get("action") or "").strip()
                    if task:
                        items.append({
                            "task": task,
                            "owner": str(item.get("owner") or item.get("assignee") or "").strip(),
                            "due": str(item.get("due") or item.get("deadline") or item.get("date") or "").strip(),
                        })
            doc[key] = items

        elif kind == "events":
            items = []
            for item in value if isinstance(value, list) else []:
                if isinstance(item, str):
                    items.append({"event": item.strip(), "date": ""})
                elif isinstance(item, dict):
                    name = str(item.get("event") or item.get("title") or item.get("name") or "").strip()
                    if name:
                        items.append({
                            "event": name,
                            "date": str(item.get("date") or item.get("due") or item.get("deadline") or "").strip(),
                        })
            doc[key] = items

    return doc


def is_empty(section: dict, doc: dict) -> bool:
    value = doc.get(section["key"])
    if section["kind"] == "paragraph":
        return not value
    return not isinstance(value, list) or len(value) == 0
