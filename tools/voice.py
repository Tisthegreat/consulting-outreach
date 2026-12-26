"""Checks a draft for phrases and shapes that make an email read like a machine wrote it."""
import contextlib, io, re

CHARS = {"\u2014": "em dash", " \u2013 ": "spaced dash", ";": "semicolon", "**": "bold", "\u2192": "arrow"}
PHRASES = """hope this finds you|hope you're doing well|i'm reaching out|i am reaching out|i am writing to|came across|
stumbled upon|exactly the kind|perfect fit|resonated|really impressed|truly|incredibly|genuinely|delve|tapestry|testament|
vibrant|pivotal|landscape|realm|leverage|unlock|elevate|empower|foster|seamless|robust|innovative|cutting-edge|
game-changer|not just|not only|would love to|i'd be happy to|let me know if|looking forward to|thanks in advance|
no pressure|it's not|i noticed that|wanted to reach out|reach out to|a quick yes|you'll love|in conclusion|furthermore|moreover|pick your brain|impressive career|inspiring journey|your journey""".replace("\n", "").split("|")


def sentences(t):
    return [s for s in re.split(r"(?<=[.!?])\s+", t.strip()) if s]


TRIPLE = re.compile(r"\b[a-z]+, (?:[a-z]+ ){0,2}[a-z]+,? (?:and|or) [a-z]+")


def middle(body):
    """The email without its greeting and sign-off, which would otherwise count as short sentences."""
    parts = [x for x in re.split(r"\n\s*\n", body.strip()) if x.strip()]
    return parts[1:-1] if len(parts) > 2 else parts


def openers(body):
    return [" ".join(re.findall(r"[a-z0-9']+", x.lower())[:3]) for x in middle(body)]


def ai_score(body):
    try:
        with contextlib.redirect_stderr(io.StringIO()):
            from texthumanize import detect_ai
            return detect_ai(body, lang="en")["score"]
    except ImportError:
        return 0  # optional package; the other checks still run


def problems(body, subject=""):
    low, out = f"{subject}\n{body}".lower().replace("\u2019", "'"), []
    hits = [n for ch, n in CHARS.items() if ch in body] + [p for p in PHRASES if re.search(rf"\b{re.escape(p)}", low)]
    if hits:
        out.append("remove: " + ", ".join(hits))
    if TRIPLE.search(" ".join(middle(body))):
        out.append("a list of three. Keep one or two")
    if re.search(r"(?m)^\s*([-*\u2022#]|\d+\.)\s", body) or re.search(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", body):
        out.append("plain text only, with no bullets or emoji")
    words = subject.split()
    if len(words) > 2 and all(w[0].isupper() for w in words if len(w) > 3):
        out.append("subject in sentence case")
    if not any(len(s.split()) < 6 for x in middle(body) for s in sentences(x)):
        out.append("add one short sentence (under 6 words)")
    score = ai_score(body)
    if score >= 0.35:
        out.append(f"reads like AI (score {score:.2f}, needs under 0.35). Join short paragraphs and use plainer words")
    return out
