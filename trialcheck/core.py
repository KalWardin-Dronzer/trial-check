"""Check one sentence about a trial against the abstract it cites."""
import json
import os
import re
import urllib.request

MODEL = os.environ.get("TRIALCHECK_MODEL", "hf.co/mradermacher/Qwen3.5-4B-SOMPOA-heresy-v2-GGUF:Q4_K_M")
HOST = os.environ.get("OLLAMA_HOST_URL", "http://localhost:11434")

OUTCOMES = [  # first match wins, so the longer names come first
    ("response duration", r"duration of response|ongoing responses?"),
    ("distant disease-free survival", r"distant disease-free|distant disease or death"),
    ("invasive disease-free survival", r"invasive disease-free|invasive disease or death"),
    ("death or distant metastasis", r"death or distant metastasis"),
    ("progression-free survival", r"progression-free|(?:progression|recurrence),? or death|alive without disease progression"
                                  r"|free(?:dom)? from disease progression|hazard ratio for (?:disease )?progression(?:[\w ,-]{0,30} or death)?"),
    ("event-free survival", r"event-free"),
    ("complete response", r"pathological complete response"),
    ("response", r"response rate|objective response|overall response|response occurred"),
    ("survival", r"overall survival|survival rate|(?:one|1)-year survival|hazard ratio for death|deaths?\b|were alive|who were alive|risk of death"),
]
NUMBER = re.compile(r"(?<![\w.-])\d+(?:\.\d+)?(?![\w.]*\w)%?")
LABEL = re.compile(r"\bgrades? \d(?:(?:,| or| to| and)+ \d)*|\b(?:at|after) \d+ (?:months?|years?)|\b\d+-(?:month|year)\b", re.I)


def sentences(text):
    return re.split(r"(?<![vV]s)(?<=[a-z0-9)\]%])\.\s+(?=[A-Z0-9])", text)


def numbers(claim):
    """The results in a claim, leaving out grades, time points and drug names."""
    return [n.rstrip("%") for n in NUMBER.findall(LABEL.sub(" ", claim))]


def outcome_at(text, position=None):
    """The outcome a number belongs to: the last one named before it, or the first after it."""
    found = []
    taken = [False] * len(text)
    for name, pattern in OUTCOMES:
        for m in re.finditer(pattern, text, re.I):
            if not any(taken[m.start():m.end()]):
                taken[m.start():m.end()] = [True] * (m.end() - m.start())
                found.append((m.start(), name))
    found.sort()
    if not found:
        return None
    before = [n for p, n in found if position is None or p < position]
    return (before or [found[0][1]])[-1 if position is not None else 0]


def ask(prompt, schema, model=None):
    body = {"model": model or MODEL, "prompt": prompt, "stream": False, "think": False, "format": schema,
            "options": {"temperature": 0, "seed": 1, "num_ctx": 4096, "num_predict": 800}}
    req = urllib.request.Request(HOST + "/api/generate", json.dumps(body).encode(), {"Content-Type": "application/json"})
    return json.loads(json.load(urllib.request.urlopen(req, timeout=300))["response"])


def obj(**fields):
    return {"type": "object", "properties": fields, "required": list(fields)}


STRING, YESNO = {"type": "string"}, {"type": "string", "enum": ["yes", "no"]}


def judge_alone(claim, abstract, ask=ask):
    """The usual approach: show a model both texts and ask."""
    a = ask(f"ABSTRACT:\n{abstract}\n\nCLAIM:\n{claim}\n\nIs every part of the claim supported by the abstract? Check the numbers, "
            "the outcome each one measures, the treatment group, and whether the result was significant. Give a short reason, then answer yes or no.",
            obj(reason=STRING, supported=YESNO))
    return a["supported"] == "yes", a["reason"]


def disproved(claim, abstract):
    """Errors that code can prove without a model: a number the abstract never gives, or one it gives for another outcome."""
    lines = sentences(abstract)
    for n in numbers(claim):
        places = [(s, m.start()) for s in lines for m in re.finditer(rf"(?<![\d.]){re.escape(n)}(?![\d]|\.\d)", s)]
        if not places:
            return f"{n} is not in the abstract"
        said, real = outcome_at(claim, claim.find(n)), {outcome_at(s, at) for s, at in places}
        if said and None not in real and said not in real:
            return f"{n} is the {' / '.join(sorted(real))} result, not {said}"
    return None


def check(claim, abstract, ask=ask):
    """(supported, reason). Code settles what it can prove, a model judges the rest, and its objections have to survive a second look."""
    proof = disproved(claim, abstract)
    if proof:
        return False, proof
    supported, reason = judge_alone(claim, abstract, ask)
    if supported:
        return True, reason
    a = ask(f"ABSTRACT:\n{abstract}\n\nCLAIM:\n{claim}\n\nA reviewer rejected this claim. Compare them again. In one short sentence, say what the abstract "
            "reports for this result, or write NONE if it never reports it. In another, say what the claim gets wrong, or write NOTHING. "
            "Then say whether the claim is wrong.", obj(abstract_says=STRING, mistake=STRING, wrong=YESNO))
    if a["wrong"] == "no":
        return True, "the first objection did not hold up: " + a["abstract_says"]
    return False, a["mistake"]
