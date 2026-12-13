"""Rank declared workflows and apply constraints to their actual execution profiles."""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass

AUDIENCES = ("beginner", "intermediate", "advanced", "educator", "researcher", "maintainer")
RUNTIMES = ("no-install", "local", "connected")
KINDS = ("skills", "repositories")
WORDS = re.compile(r"[a-z0-9]+")
COMMON = {
    "a",
    "active",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "can",
    "check",
    "data",
    "do",
    "does",
    "for",
    "from",
    "get",
    "how",
    "i",
    "in",
    "inference",
    "is",
    "it",
    "learn",
    "me",
    "model",
    "models",
    "my",
    "of",
    "on",
    "or",
    "our",
    "please",
    "project",
    "repository",
    "run",
    "show",
    "the",
    "then",
    "this",
    "to",
    "use",
    "using",
    "want",
    "what",
    "when",
    "where",
    "which",
    "with",
    "you",
    "your",
}


def normalized(text: str) -> str:
    return " ".join(WORDS.findall(text.casefold()))


def terms(text: str) -> set[str]:
    return set(normalized(text).split()) - COMMON


def qualification(statuses: Iterable[str]) -> str:
    """Summarize a route using only the outcomes of its bound runs."""
    outcomes = set(statuses)
    return next(
        (status for status in ("fail", "unavailable", "pass") if status in outcomes),
        "reference",
    )


@dataclass(frozen=True)
class RouteFilters:
    kind: str | None = None
    pack: str = "all"
    audience: str | None = None
    minutes: int | None = None
    runtime: str | None = None

    def allows(self, profile: dict) -> bool:
        minutes = profile.get("minutes")
        return (
            (self.audience is None or self.audience in profile.get("audiences", []))
            and (self.minutes is None or (minutes is not None and minutes <= self.minutes))
            and (self.runtime is None or self.runtime == profile.get("runtime"))
        )

    @property
    def uses_profile(self) -> bool:
        return any(value is not None for value in (self.audience, self.minutes, self.runtime))


def relevance(query: str, identifier: str, aliases: list[str], text: str) -> tuple[int, list[str]]:
    words = terms(query)
    phrase = f" {normalized(query)} "
    if phrase.strip() == normalized(identifier):
        return 150, [identifier]

    literal = []
    related = set()
    for alias in dict.fromkeys(aliases):
        if names := normalized(alias):
            if f" {names} " in phrase and terms(alias):
                literal.append(alias)
            related.update(terms(alias) & words)
    if not literal and len(related) < 2:
        return 0, []
    # Use the most specific exact phrase. Repeated synonyms should not inflate the score.
    phrase_score = max((7 + 5 * len(terms(alias)) for alias in literal), default=0)
    score = phrase_score + 4 * len(related) + min(4, len(terms(text) & words))
    return score, literal or sorted(related)
