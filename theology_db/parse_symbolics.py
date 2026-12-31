"""Parse symbolics.dev v1 document JSON into units and proof citations."""

from __future__ import annotations

from theology_db.textutil import clean_text


def _join_question(question: str | None, answer: str | None) -> str | None:
    if question and answer:
        return f"Q: {question}\nA: {answer}"
    return question or answer


def _proofs_from_segments(segments) -> list[tuple[str | None, str]]:
    out: list[tuple[str | None, str]] = []
    if not segments:
        return out
    for seg in segments:
        if not isinstance(seg, dict):
            continue
        refs = seg.get("refs") or []
        if refs:
            for ref in refs:
                printed = clean_text(ref.get("printed"))
                for osis in ref.get("osis") or []:
                    osis_clean = clean_text(osis)
                    if osis_clean:
                        out.append((printed, osis_clean))
        else:
            for printed in seg.get("proofs") or []:
                printed_clean = clean_text(printed)
                if printed_clean:
                    out.append((printed_clean, ""))
    return out


def parse_symbolics_document(data: dict) -> dict:
    """Return document metadata, units, and raw proof citations. No generated text."""
    units: list[dict] = []
    sort_order = 0

    for prose in data.get("prose") or []:
        text = clean_text(prose.get("text"))
        heading = clean_text(prose.get("title")) or clean_text(prose.get("name"))
        if not text:
            continue
        sort_order += 1
        units.append(
            {
                "unit_kind": "prose",
                "chapter_number": None,
                "unit_number": None,
                "section_number": None,
                "heading": heading,
                "question": None,
                "answer": None,
                "text": text,
                "sort_order": sort_order,
                "proofs": [],
            }
        )

    sections = {s.get("number"): clean_text(s.get("title")) for s in (data.get("sections") or [])}

    for chapter in data.get("chapters") or []:
        ch_num = chapter.get("number")
        ch_title = clean_text(chapter.get("title"))
        for para in chapter.get("paragraphs") or []:
            text = clean_text(para.get("text"))
            if not text:
                continue
            sort_order += 1
            units.append(
                {
                    "unit_kind": "paragraph",
                    "chapter_number": ch_num,
                    "unit_number": para.get("number"),
                    "section_number": None,
                    "heading": ch_title,
                    "question": None,
                    "answer": None,
                    "text": text,
                    "sort_order": sort_order,
                    "proofs": _proofs_from_segments(para.get("segments")),
                }
            )

    for question in data.get("questions") or []:
        q = clean_text(question.get("question"))
        a = clean_text(question.get("answer"))
        text = _join_question(q, a)
        if not text:
            continue
        section_number = question.get("section")
        heading = sections.get(section_number) if section_number is not None else None
        sort_order += 1
        units.append(
            {
                "unit_kind": "question",
                "chapter_number": None,
                "unit_number": question.get("number"),
                "section_number": section_number,
                "heading": heading,
                "question": q,
                "answer": a,
                "text": text,
                "sort_order": sort_order,
                "proofs": _proofs_from_segments(question.get("segments")),
            }
        )

    for clause in data.get("clauses") or []:
        text = clean_text(clause.get("text"))
        if not text:
            continue
        sort_order += 1
        units.append(
            {
                "unit_kind": "clause",
                "chapter_number": None,
                "unit_number": clause.get("number"),
                "section_number": None,
                "heading": None,
                "question": None,
                "answer": None,
                "text": text,
                "sort_order": sort_order,
                "proofs": _proofs_from_segments(clause.get("segments")),
            }
        )

    if not units:
        text = clean_text(data.get("text"))
        if text:
            paragraphs = [clean_text(p) for p in text.split("\n\n")]
            n = 0
            for para in paragraphs:
                if not para:
                    continue
                n += 1
                sort_order += 1
                units.append(
                    {
                        "unit_kind": "paragraph",
                        "chapter_number": None,
                        "unit_number": n,
                        "section_number": None,
                        "heading": clean_text(data.get("title")),
                        "question": None,
                        "answer": None,
                        "text": para,
                        "sort_order": sort_order,
                        "proofs": [],
                    }
                )

    tradition = data.get("tradition") or []
    if isinstance(tradition, list):
        tradition_s = ", ".join(str(t) for t in tradition if t) or None
    else:
        tradition_s = clean_text(tradition)

    return {
        "document_id": data.get("id"),
        "kind": clean_text(data.get("kind")),
        "title": clean_text(data.get("title")),
        "short_title": clean_text(data.get("short")),
        "year": data.get("year"),
        "edition": clean_text(data.get("edition")),
        "tradition": tradition_s,
        "aliases": [clean_text(a) for a in (data.get("aliases") or []) if clean_text(a)],
        "units": units,
        "sections": [
            {"number": s.get("number"), "title": clean_text(s.get("title"))}
            for s in (data.get("sections") or [])
            if clean_text(s.get("title"))
        ],
        "chapter_titles": [
            {"number": ch.get("number"), "title": clean_text(ch.get("title"))}
            for ch in (data.get("chapters") or [])
            if clean_text(ch.get("title"))
        ],
    }
