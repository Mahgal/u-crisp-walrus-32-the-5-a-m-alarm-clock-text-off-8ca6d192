"""Entry program for u-crisp-walrus-32-the-5-a-m-alarm-clock-text-off-8ca6d192.

Writes the 5 A.M. alarm-clock text to entry.txt under
MAKEFUN_OUTPUT_DIR (default /output). Deterministic,
standard library only, no network, no randomness, no clock.

How the text is built:

* The brief warns that familiar snooze-button material
  loses, so the clock does not beg or threaten. It
  reports a staffing problem: the motivational speaker
  who inspired the 5 a.m. alarm is not on shift.
* "You set me during a motivational video" is the whole
  backstory in seven words -- every reader has made a
  heroic plan at midnight and met it again at dawn.
* "That man is not here. I am." gives the clock the dry
  loyalty of the only witness who showed up, and the
  short sentences read like an actual text thread.
* Revised once before this rewrite: "Get up." replaced
  "Rise and shine.", because the clock that watched the
  video knows better than to quote it back.
* Gate is 140 characters, ending with a period; at 87
  it fits one lock-screen glance, which is where it lands.
"""
import hashlib
import json
import os
import sys

LINE = (
    "It's 5 a.m. You set me during a motivational video. "
    "That man is not here. I am. Get up."
)
LIMIT = 140
EXPECTED_ANCHORS = ("5 a.m.", "motivational video", "not here", "Get up.")


def entry_line() -> str:
    """Return the entry, refusing anything the gate would refuse."""
    line = LINE.strip()
    assert line, "entry must not be empty"
    assert 1 <= len(line) <= LIMIT, f"entry is {len(line)} chars, limit {LIMIT}"
    assert "\n" not in line, "entry must be one line"
    assert "\r" not in line, "entry must not contain a carriage return"
    assert line == LINE, "entry must not rely on runtime trimming"
    assert line.endswith("."), "brief requires a closing period"
    return line


def digest(line: str) -> str:
    """Short stable fingerprint of the exact entry bytes."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()[:16]


def long_digest(line: str) -> str:
    """Full SHA-256, for readers who want to verify by hand."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()


def word_stats(line: str) -> dict:
    """Word-level shape: counts a human can sanity-check."""
    words = line.split()
    stripped = [w.strip(".,;:!?\"'") for w in words]
    lengths = [len(w) for w in stripped]
    return {
        "words": len(words),
        "longest_word": max(lengths),
        "shortest_word": min(lengths),
        "average_word_len": round(sum(lengths) / len(lengths), 2),
        "unique_words": len({w.lower() for w in stripped}),
    }


def punctuation_profile(line: str) -> dict:
    """Short sentences, texted one at a time."""
    return {
        "commas": line.count(","),
        "periods": line.count("."),
        "exclamations": line.count("!"),
        "questions": line.count("?"),
        "ends_with_period": line.endswith("."),
    }


def sentence_profile(line: str) -> dict:
    """Five beats: time, backstory, absence, presence, order."""
    sentences = [s.strip() for s in line.rstrip(".").split(". ")]
    return {
        "sentences": len(sentences),
        "sentence_chars": [len(s) for s in sentences],
        "first_sentence": sentences[0],
        "last_sentence": sentences[-1],
    }


def anchor_check(line: str) -> dict:
    """Time, video, absence and order must all survive."""
    return {anchor: (anchor in line) for anchor in EXPECTED_ANCHORS}


def audit(line: str) -> dict:
    """Full deterministic audit of the entry's shape and anchors."""
    report = {
        "chars": len(line),
        "limit": LIMIT,
        "headroom": LIMIT - len(line),
        "digest": digest(line),
        "long_digest": long_digest(line),
        "is_ascii": line.isascii(),
    }
    report.update(word_stats(line))
    report.update(punctuation_profile(line))
    report.update(sentence_profile(line))
    report["anchors"] = anchor_check(line)
    return report


def render_audit(report: dict) -> str:
    """Stable JSON rendering: sorted keys, fixed indentation."""
    return json.dumps(report, indent=2, sort_keys=True)


def selftest() -> int:
    """Run every invariant twice; both runs must agree exactly."""
    first = entry_line()
    second = entry_line()
    assert first == second, "entry_line is not deterministic"
    assert digest(first) == digest(second)
    assert long_digest(first).startswith(digest(first))
    report_a = audit(first)
    report_b = audit(second)
    assert report_a == report_b, "audit is not deterministic"
    assert render_audit(report_a) == render_audit(report_b)
    assert report_a["chars"] == len(first)
    assert report_a["headroom"] >= 0
    assert all(report_a["anchors"].values()), "a joke anchor went missing"
    # Revision pass: the order "Get up" must be the final
    # sentence, after the clock establishes it showed up.
    assert report_a["last_sentence"] == "Get up"
    assert report_a["ends_with_period"]
    payload = (first + "\n").encode("utf-8")
    assert payload.decode("utf-8").rstrip("\n") == first
    print(f"selftest ok: {len(first)}/{LIMIT} chars, digest {digest(first)}")
    print(render_audit(report_a))
    return 0


def write_entry(line: str) -> str:
    """Write entry.txt under MAKEFUN_OUTPUT_DIR and return its path."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    return path


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        return selftest()
    if "--audit" in argv:
        print(render_audit(audit(entry_line())))
        return 0
    line = entry_line()
    path = write_entry(line)
    print(f"wrote {path}: {len(line)}/{LIMIT} chars, digest {digest(line)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
