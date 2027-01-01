"""Redraw the GitHub activity panels from public data.

Run: python scripts/update_stats.py
If GitHub cannot be read, the script stops and the existing panels stay as they are.
"""
import json
import os
import re
import urllib.request
from collections import Counter
from datetime import date, datetime, timedelta, timezone

from design import EDGE, INK, MUTED, PURPLE, Canvas

USER = "Fujimori-Zeta"


def fetch(url):
    headers = {"User-Agent": "profile-stats"}
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as reply:
        return reply.read().decode("utf-8")


def parse_days(page):
    """Map each date on a contribution calendar to its count."""
    cells = {}
    for tag in re.findall(r"<td[^>]*data-date=[^>]*>", page):
        cells[re.search(r'\bid="([^"]+)"', tag)[1]] = date.fromisoformat(re.search(r'data-date="([^"]+)"', tag)[1])
    tips = re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>\s*(No|[\d,]+) contribution', page)
    days = {cells[key]: 0 if n == "No" else int(n.replace(",", "")) for key, n in tips if key in cells}
    if not days or len(days) != len(cells):
        raise SystemExit("The contribution calendar format has changed; keeping the old panels.")
    return days


def streaks(days, today):
    """Return (current, longest). Today only counts once it has a contribution."""
    longest = run = 0
    for day in sorted(d for d in days if d <= today):
        run = run + 1 if days[day] else 0
        longest = max(longest, run)
    day = today if days.get(today) else today - timedelta(days=1)
    current = 0
    while days.get(day):
        current, day = current + 1, day - timedelta(days=1)
    return current, longest


def collect():
    today = datetime.now(timezone.utc).date()
    joined = int(json.loads(fetch(f"https://api.github.com/users/{USER}"))["created_at"][:4])
    days = {}
    for year in range(joined, today.year + 1):
        days |= parse_days(fetch(f"https://github.com/users/{USER}/contributions?from={year}-01-01&to={year}-12-31"))
    languages = Counter()
    for repo in json.loads(fetch(f"https://api.github.com/users/{USER}/repos?per_page=100")):
        if not repo["fork"]:
            languages.update(json.loads(fetch(repo["languages_url"])))
    return days, languages, today, joined


def weekly(days, today):
    start = today - timedelta(days=52 * 7 - 1)
    return [sum(days.get(start + timedelta(days=w * 7 + d), 0) for d in range(7)) for w in range(52)], start


def draw(name, width, stacked, days, languages, today, joined):
    weeks, start = weekly(days, today)
    current, longest = streaks(days, today)
    past = [n for d, n in days.items() if d <= today]
    plural = lambda n: f"{n} day" + ("" if n == 1 else "s")
    facts = [(str(sum(past)), f"contributions since {joined}"), (plural(current), "current streak"),
             (plural(longest), "longest streak")]
    total = sum(languages.values()) or 1
    top = [(k, v / total) for k, v in languages.most_common(4)]
    share = lambda p: "<1%" if p < .01 else ">99%" if .995 <= p < 1 else f"{p:.0%}"
    height = 372 + len(top) * 36 if stacked else max(278, 148 + len(top) * 36)
    c = Canvas(width, height, "GitHub activity",
               "; ".join(f"{v} {k}" for v, k in facts) + f"; {sum(weeks)} contributions in the last 52 weeks. "
               "Languages by code size: " + ", ".join(f"{k} {share(p)}" for k, p in top) + ".")
    c.panel()
    pad = 28
    step = (width - 2 * pad) / 3
    for i, (value, label) in enumerate(facts):
        if stacked:
            c.text(pad, 48 + i * 36, value, 21, "title")
            c.text(pad + 104, 48 + i * 36, label, 14, fill=MUTED)
        else:
            c.text(pad + i * step, 54, value, 27, "title")
            c.text(pad + i * step, 78, label, 14, fill=MUTED)
    # Contributions per week, oldest on the left.
    y = 164 if stacked else 122
    chart = width - 2 * pad if stacked else 440
    c.text(pad, y, "Contributions per week", 14, "title")
    base, slot, peak = y + 112, chart / 52, max(weeks) or 1
    for i, n in enumerate(weeks):
        if n:
            tall = max(4, n / peak * 74)
            bar, r = slot - 2, 2
            c.add(f'<path d="M{pad + i * slot:.1f} {base}v{r - tall:.1f}q0 {-r} {r} {-r}h{bar - 2 * r:.1f}'
                  f'q{r} 0 {r} {r}v{tall - r:.1f}z" fill="{PURPLE}"/>')
    c.add(f'<path d="M{pad} {base + .5}h{chart}" stroke="{EDGE}"/>')
    c.text(pad, base + 20, f"{start:%b %Y}", 12, fill=MUTED)
    c.text(pad + chart, base + 20, f"{today:%b %Y}", 12, fill=MUTED, anchor="end")
    c.text(pad + chart, y, f"best week: {max(weeks)}", 12, fill=MUTED, anchor="end")
    # Share of code by language.
    x, y = (pad, 342) if stacked else (532, 122)
    c.text(x, y, "Languages by code size", 14, "title")
    full = width - pad - x
    for i, (language, p) in enumerate(top):
        row = y + 30 + i * 36
        c.text(x, row, language, 13, fill=INK)
        c.text(x + full, row, share(p), 13, fill=MUTED, anchor="end")
        c.add(f'<rect x="{x}" y="{row + 8}" width="{full}" height="4" rx="2" fill="{EDGE}"/>'
              f'<rect x="{x}" y="{row + 8}" width="{max(4, full * p):.1f}" height="4" rx="2" fill="{PURPLE}"/>')
    c.save(name)


if __name__ == "__main__":
    data = collect()
    draw("stats.svg", 840, False, *data)
    draw("stats-mobile.svg", 400, True, *data)
