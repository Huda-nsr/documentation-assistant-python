"""Builds the instruction sent to the local model.

Design goals:
  - Return strict JSON (Ollama runs in JSON mode) so parsing is reliable.
  - Preserve dates, numbers, names, and owners EXACTLY as written.
  - Never upgrade a proposal into a decision, or an estimate into a commitment.
  - Leave sections empty rather than padding them with filler.
The document type, audience, and tone only steer wording — never the facts.
"""

DOC_TYPES = ["Auto-detect", "Meeting Minutes", "Interview Summary", "Project Update", "Decision Log"]
AUDIENCES = ["Internal", "Executive", "Client", "Team"]
TONES = ["Neutral, professional", "Formal", "Concise", "Detailed"]


def build_prompt(notes: str, title: str = "", doc_type: str = "Auto-detect",
                 audience: str = "Internal", tone: str = "Neutral, professional") -> str:
    title_hint = (
        f'The user provided this title: "{title}". Use it as the "title".'
        if title else 'Infer a short, specific "title" from the notes.'
    )
    type_hint = (
        "Infer the most fitting document type from the content."
        if doc_type == "Auto-detect"
        else f'Frame the document as: {doc_type}.'
    )

    return f"""You are a meticulous documentation assistant. Turn the raw notes below into a clean, structured record.

STRICT RULES
- Reorganize and clarify wording, but do NOT add facts that are not in the notes.
- Preserve every date, time, number, amount, budget, KPI, and person's name EXACTLY as written.
- Do NOT upgrade a proposal, suggestion, or estimate into a firm decision or commitment. Keep the original modality (e.g. "proposed", "might", "aims to").
- Attribute action items to the owner named in the notes. If no owner is named, leave "owner" empty — never guess.
- If a section has no relevant content, return an empty array (or empty string for the summary). Do not invent content to fill space.
- Anything genuinely unclear goes under "clarifications" rather than being guessed at.

STYLE (affects wording only, never facts)
- {type_hint}
- Audience: {audience}.
- Tone: {tone}.

{title_hint}

Return ONLY valid JSON in exactly this shape:
{{
  "title": "string",
  "date": "the meeting/interview date if stated, else empty",
  "executiveSummary": "2-4 sentence plain-language overview",
  "discussion": ["key discussion points"],
  "decisions": ["decisions that were actually made"],
  "actionItems": [{{ "task": "string", "owner": "string", "due": "string" }}],
  "nextSteps": ["what happens next"],
  "upcomingEvents": [{{ "event": "string", "date": "string" }}],
  "concerns": ["risks or concerns raised"],
  "clarifications": ["open questions or items needing follow-up"]
}}

RAW NOTES:
\"\"\"
{notes}
\"\"\""""
