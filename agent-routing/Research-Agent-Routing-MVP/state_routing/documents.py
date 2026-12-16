"""Read-only document adapter using a caller-supplied answer model."""
from collections import Counter
from dataclasses import dataclass
import re
from typing import Callable

from .sdk import Answer, Observation, Usage


@dataclass(frozen=True)
class Document:
    id: str
    text: str
    primary: bool = False


Reader = Callable[[str, tuple[Document, ...]], tuple[Answer, Usage]]


def words(text):
    return re.findall(r"\w+", text.casefold())


class DocumentSession:
    """Retrieve from a supplied corpus and accept citations only to seen documents."""

    def __init__(self, question: str, documents: list[Document], reader: Reader):
        if not question.strip():
            raise ValueError("Question must not be empty.")
        if len({doc.id for doc in documents}) != len(documents):
            raise ValueError("Document IDs must be unique.")
        query = Counter(words(question))
        ranked = []
        for doc in documents:
            overlap = sum((query & Counter(words(doc.text))).values())
            if overlap:
                ranked.append((overlap, doc))
        ranked.sort(key=lambda item: (-item[0], item[1].id))
        self._remaining = [doc for _, doc in ranked]
        self._visible = []
        self._reader = reader
        self._question = question
        self._draft = None
        self._supported = False
        self._conflict = False
        self._stalled = False

    def _read(self):
        draft, usage = self._reader(self._question, tuple(self._visible))
        allowed = {doc.id for doc in self._visible}
        citations = tuple(dict.fromkeys(
            citation for citation in draft.citations if citation in allowed
        ))
        draft = Answer(draft.text, citations)
        previous = self._draft
        self._conflict = bool(previous and previous.text and draft.text
                              and words(previous.text) != words(draft.text))
        self._draft = draft
        terms = " ".join(words(draft.text))
        self._supported = bool(terms) and any(
            f" {terms} " in f" {' '.join(words(doc.text))} "
            for doc in self._visible if doc.id in citations
        )
        return draft, usage

    def observe(self):
        return Observation(
            not self._visible or (self._draft is not None and not self._draft.text),
            self._conflict, not self._supported,
            False, self._stalled, not any(doc.primary for doc in self._visible),
        )

    def perform(self, action):
        if action not in ("search", "verify", "recover"):
            raise ValueError(f"Unknown tool action: {action}")
        if action == "recover":
            self._stalled = True
            return Usage(0)
        width = 1 if action == "search" else 2
        added = self._remaining[:width]
        del self._remaining[:width]
        self._visible.extend(added)
        self._stalled = not added
        if action == "verify" and self._visible:
            return self._read()[1]
        if added:
            self._draft = None
            self._supported = False
            self._conflict = False
        return Usage(0)

    def answer(self):
        if self._draft is not None:
            return self._draft, Usage(0)
        if not self._visible:
            return Answer(""), Usage(0)
        return self._read()
