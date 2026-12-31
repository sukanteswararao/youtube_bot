"""Offline YouTube editorial checks. No posting or credential access."""
import argparse
import csv
import json
import math
import re
import statistics
import sys
from pathlib import Path


def tokens(text):
    return re.findall(r"[a-z0-9\u0c00-\u0c7f]+", text.casefold())


def hook(text):
    words = tokens(text)
    if not words:
        raise ValueError("Supply a spoken hook")
    checks = {
        "brief": len(words) <= 12,
        "concrete": bool(re.search(r"\d|గుడ్డు|నీళ్ల|పొలం|రైతు|గ్లాసు|ఇల్లు|గింజ|\b(egg|field|glass|phone|water)\b", text, re.I)),
        "curiosity": bool(re.search(r"\?|ఎందుకు|ఎలా|ఎక్కడ|కానీ|\b(why|how|but|what)\b", text, re.I)),
        "action": bool(re.search(r"తేల|మునిగ|పోయి|కలిప|పెరిగ|వచ్చ|చేశ|float|sink|built|made|tried|changed", text, re.I)),
        "immediate": words[0] not in {"hello", "hi", "welcome", "హాయ్", "నమస్కారం"},
    }
    return {"score_out_of_five": sum(checks.values()), "checks": checks}


def package(title, thumb):
    if not tokens(title) or not tokens(thumb):
        raise ValueError("Supply both title and thumbnail text")
    a, b = set(tokens(title)), set(tokens(thumb))
    return dict(shared=sorted(a & b), title_length=len(title), thumb_words=len(tokens(thumb)),
                review_mobile_length=len(title) > 60 or len(tokens(thumb)) > 5,
                vague=sorted((a | b) & {"amazing", "secret", "things", "crazy", "అద్భుతం", "రహస్యం"}))


def seconds(stamp):
    parts = stamp.replace(",", ".").split(":")
    return sum(float(p) * 60 ** i for i, p in enumerate(reversed(parts)))


def subtitles(path):
    data = Path(path).read_text(encoding="utf-8-sig")
    rows = []
    pat = r"((?:\d+:)?\d+:\d+[,.]\d+)\s*-->\s*((?:\d+:)?\d+:\d+[,.]\d+)"
    for block in re.split(r"\n\s*\n", data.strip()):
        match = re.search(pat, block)
        if not match:
            continue
        start, end = map(seconds, match.groups())
        body = " ".join(block[match.end():].split("\n")[1:]).strip()
        if not body or end <= start or (rows and start < rows[-1][0]):
            raise ValueError("Check caption timing and text")
        rows.append((start, end, body))
    if not rows:
        raise ValueError("No timed subtitles")
    return rows


def edit(path):
    result, last, prev = [], 0, []
    for start, end, body in subtitles(path):
        words = tokens(body)
        if start-last >= 1:
            result.append([last, start, "check gap against audio"])
        if words and words == prev:
            result.append([start, end, "possible retake"])
        if set(words) & {"umm", "uh", "um", "ఎమ్", "ఉమ్"}:
            result.append([start, end, "check filler in context"])
        last, prev = max(last, end), words
    return result


def viral(path):
    groups, ranked, skipped = {}, [], []
    for row in json.loads(Path(path).read_text(encoding="utf-8-sig")):
        key = row["channel"], row.get("format"), row.get("age_group")
        if not row["title"] or type(row["views"]) is not int or row["views"] < 0:
            raise ValueError("Expected title and nonnegative integer views")
        groups.setdefault(key, []).append(row)
    for key, group in groups.items():
        median = statistics.median(row["views"] for row in group)
        if len(group) < 4 or not median:
            skipped.append(dict(group=key, size=len(group), median=median))
            continue
        for row in group:
            ranked.append(dict(**{k: row.get(k) for k in ("channel","title","url","views","format","age_group")},
                               baseline=median, sample=len(group), multiple=row["views"]/median))
    ranked.sort(key=lambda row: -row["multiple"])
    return {"top": ranked[:5], "skipped": skipped}


def retention(csv_path, srt):
    rows, points = subtitles(srt), []
    with open(csv_path, encoding="utf-8-sig", newline="") as src:
        for row in csv.DictReader(src):
            t, pct = float(row["seconds"]), float(row["retention_pct"].strip().rstrip("%"))
            if not all(math.isfinite(x) and x >= 0 for x in (t, pct)) or (points and t <= points[-1][0]):
                raise ValueError("Use increasing seconds and nonnegative percentages")
            points.append((t, pct))
    if len(points) < 2:
        raise ValueError("Need at least two retention points")
    changes = [(a-b, left, right) for (left, a), (right, b) in zip(points, points[1:])]
    loss, start, end = max(changes)
    return dict(largest_drop_pp=round(max(0, loss), 3), interval=[start, end] if loss > 0 else None,
                opening=points[:sum(t <= 30 for t, v in points)],
                transcript=[r for r in rows if r[0] < end and r[1] > start] if loss > 0 else [],
                increases=[x for x in changes if x[0] < 0])


def chapters(path, runtime, count):
    runtime, count = int(runtime), int(count)
    rows = subtitles(path)
    if runtime < 30 or count < 3 or rows[-1][1] > runtime:
        raise ValueError("Check runtime, chapter count and final cue")
    count = min(count, runtime//10)
    candidates = {int(start): text for start, end, text in rows}
    marks = [0]
    for i in range(1, count):
        possible = [t for t in candidates if marks[-1]+10 <= t <= runtime-10*(count-i)]
        if possible:
            marks.append(min(possible, key=lambda t: abs(t-runtime*i/count)))
    if len(marks) < 3:
        raise ValueError("Insufficient spaced cue boundaries. Review manually.")
    return [f"{t//60:02d}:{t%60:02d} " + " ".join(candidates.get(t, rows[0][2]).split()[:7]) for t in marks]


MODES = {f.__name__: f for f in (hook, package, edit, viral, retention, chapters)}
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=MODES)
    parser.add_argument("inputs", nargs="+")
    args = parser.parse_args()
    try:
        result = MODES[args.mode](*args.inputs)
    except (TypeError, ValueError, KeyError, OSError) as error:
        parser.error(str(error))
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))

