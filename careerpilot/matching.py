"""Transparent keyword matching; never claims to determine eligibility."""
import re


def contains(text, phrase):
    return bool(re.search(r"(?<![\w])" + re.escape(phrase) + r"(?![\w])", text, re.IGNORECASE))


def analyze(job, profile):
    title = job["title"].casefold()
    tokens = set(re.findall(r"\w+", title))
    target = any(set(re.findall(r"\w+", t.casefold())) <= tokens for t in profile.get("target_titles", []) if t.strip())
    location = any(contains(job["location"], p) for p in profile.get("preferred_locations", []) if p.strip())
    vocabulary = {s.casefold(): s for s in profile.get("skill_vocabulary", []) + profile.get("skills", []) if s.strip()}
    known = {s.casefold() for s in profile.get("skills", [])}
    text = job["title"] + " " + job["description"]
    mentioned = sorted([s for s in vocabulary.values() if contains(text, s)], key=str.casefold)
    matched = [s for s in mentioned if s.casefold() in known]
    gaps = [s for s in mentioned if s.casefold() not in known]
    coverage = round(100 * len(matched) / len(mentioned)) if mentioned else None
    score = (40 if target else 0) + (15 if location else 0) + round(45 * (coverage or 0) / 100)
    return {"score": score, "title_match": target, "location_hint": location, "keyword_coverage": coverage, "matched": matched, "unverified_mentions": gaps, "eligibility": "manual review required"}
