#!/usr/bin/env python3
"""Generate crisp, self-hosted SVGs for cherishgoyal's GitHub profile README.

Reads live GitHub GraphQL metrics via GH_TOKEN/GITHUB_TOKEN (or a local JSON file
passed via --input-json) and writes assets/banner.svg, assets/stats.svg,
assets/languages.svg, and assets/footer.svg using pure GitHub-safe SVG primitives.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

USERNAME = "cherishgoyal"
GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    repositories(first: 50, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes {
        name
        stargazerCount
        forkCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    allPublic: repositories(first: 1, ownerAffiliations: OWNER, privacy: PUBLIC) {
      totalCount
    }
    pullRequests(first: 30, states: MERGED, orderBy: {field: UPDATED_AT, direction: DESC}) {
      totalCount
      nodes {
        number
        title
        url
        mergedAt
        additions
        deletions
        repository {
          nameWithOwner
          isPrivate
          url
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      totalRepositoryContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays { date contributionCount }
        }
      }
    }
  }
}
"""

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Inter', Helvetica, Arial, sans-serif"
FONT_MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def fetch_graphql(token: str) -> dict:
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": USERNAME}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "cherishgoyal-profile-generator",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GraphQL error: {data['errors']}")
    return data


def build_banner_svg() -> str:
    grid_lines = []
    for x in range(0, 1201, 48):
        grid_lines.append(f'<line x1="{x}" y1="0" x2="{x}" y2="300" stroke="#1E293B" stroke-width="1" opacity="0.38"/>')
    for y in range(0, 301, 48):
        grid_lines.append(f'<line x1="0" y1="{y}" x2="1200" y2="{y}" stroke="#1E293B" stroke-width="1" opacity="0.38"/>')
    grid_str = "\n    ".join(grid_lines)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="300" viewBox="0 0 1200 300" role="img" aria-label="Cherish Goyal — Building reliable web apps, fintech tools and interactive interfaces">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#070B10"/>
      <stop offset="55%" stop-color="#0C131C"/>
      <stop offset="100%" stop-color="#0A1718"/>
    </linearGradient>
    <radialGradient id="glow-a" cx="18%" cy="18%" r="55%">
      <stop offset="0%" stop-color="#10B981" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#10B981" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glow-b" cx="88%" cy="82%" r="48%">
      <stop offset="0%" stop-color="#14B8A6" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#14B8A6" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="accent-line" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#10B981" stop-opacity="0"/>
      <stop offset="22%" stop-color="#10B981" stop-opacity="0.95"/>
      <stop offset="65%" stop-color="#34D399" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="#14B8A6" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="name-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#F8FAFC"/>
      <stop offset="100%" stop-color="#CBD5E1"/>
    </linearGradient>
    <clipPath id="card-clip">
      <rect x="1" y="1" width="1198" height="298" rx="18"/>
    </clipPath>
    <style>
      .pulse {{
        animation: pulseDot 2.6s ease-in-out infinite;
      }}
      @keyframes pulseDot {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.35; }}
      }}
    </style>
  </defs>

  <g clip-path="url(#card-clip)">
    <rect x="0" y="0" width="1200" height="300" fill="url(#bg)"/>
    {grid_str}
    <rect x="0" y="0" width="1200" height="300" fill="url(#glow-a)"/>
    <rect x="0" y="0" width="1200" height="300" fill="url(#glow-b)"/>
    <rect x="0" y="0" width="1200" height="3" fill="url(#accent-line)"/>
    <rect x="0" y="297" width="1200" height="3" fill="url(#accent-line)"/>

    <!-- Left identity block -->
    <g transform="translate(64, 52)">
      <rect x="0" y="0" width="46" height="46" rx="12" fill="#0D1F1B" stroke="#10B981" stroke-opacity="0.65" stroke-width="1.5"/>
      <text x="23" y="30" text-anchor="middle" font-family="{FONT_MONO}" font-size="18" font-weight="700" fill="#34D399" letter-spacing="-0.5">CG</text>

      <circle class="pulse" cx="68" cy="23" r="4.5" fill="#10B981"/>
      <text x="82" y="28" font-family="{FONT_MONO}" font-size="12.5" font-weight="600" fill="#94A3B8" letter-spacing="1.6">BANGALORE, INDIA · B.TECH CSE @ BOSSCODER SCHOOL OF TECHNOLOGY</text>
    </g>

    <text x="64" y="176" font-family="{FONT_SANS}" font-size="60" font-weight="800" fill="url(#name-grad)" letter-spacing="-1.6">Cherish Goyal<tspan fill="#10B981">.</tspan></text>
    <text x="66" y="218" font-family="{FONT_SANS}" font-size="21" font-weight="400" fill="#CBD5E1" letter-spacing="-0.2">Building reliable web apps, fintech tools &amp; interactive interfaces.</text>

    <!-- Bottom pill tags -->
    <g transform="translate(64, 244)" font-family="{FONT_MONO}" font-size="12" font-weight="600">
      <rect x="0" y="0" width="110" height="28" rx="14" fill="#0D1F1B" stroke="#10B981" stroke-opacity="0.45"/>
      <text x="55" y="18" text-anchor="middle" fill="#6EE7B7">FinTech</text>

      <rect x="122" y="0" width="128" height="28" rx="14" fill="#111827" stroke="#334155"/>
      <text x="186" y="18" text-anchor="middle" fill="#CBD5E1">Full-Stack</text>

      <rect x="262" y="0" width="136" height="28" rx="14" fill="#111827" stroke="#334155"/>
      <text x="330" y="18" text-anchor="middle" fill="#CBD5E1">Interactive UI</text>
    </g>

    <!-- Right status card -->
    <g transform="translate(862, 54)">
      <rect x="0" y="0" width="274" height="192" rx="16" fill="#0B121B" fill-opacity="0.88" stroke="#1E293B" stroke-width="1.5"/>
      <rect x="0" y="0" width="274" height="36" rx="16" fill="#111A26"/>
      <rect x="0" y="20" width="274" height="16" fill="#111A26"/>
      <line x1="0" y1="36" x2="274" y2="36" stroke="#1E293B" stroke-width="1"/>
      <circle cx="20" cy="18" r="4.5" fill="#EF4444" opacity="0.85"/>
      <circle cx="36" cy="18" r="4.5" fill="#F59E0B" opacity="0.85"/>
      <circle cx="52" cy="18" r="4.5" fill="#10B981" opacity="0.85"/>
      <text x="72" y="22" font-family="{FONT_MONO}" font-size="11.5" fill="#64748B">~/cherishgoyal.json</text>

      <g font-family="{FONT_MONO}" font-size="12.5" transform="translate(20, 66)">
        <text x="0" y="0" fill="#64748B">&#123;</text>
        <text x="14" y="22"><tspan fill="#6EE7B7">"handle"</tspan><tspan fill="#64748B">:&#160;</tspan><tspan fill="#E2E8F0">"@cherishgoyal"</tspan><tspan fill="#64748B">,</tspan></text>
        <text x="14" y="44"><tspan fill="#6EE7B7">"focus"</tspan><tspan fill="#64748B">:&#160;</tspan><tspan fill="#E2E8F0">"full-stack &amp; ai"</tspan><tspan fill="#64748B">,</tspan></text>
        <text x="14" y="66"><tspan fill="#6EE7B7">"stack"</tspan><tspan fill="#64748B">:&#160;</tspan><tspan fill="#E2E8F0">["TS", "JS", "Py"]</tspan><tspan fill="#64748B">,</tspan></text>
        <text x="14" y="88"><tspan fill="#6EE7B7">"status"</tspan><tspan fill="#64748B">:&#160;</tspan><tspan fill="#34D399">"shipping"</tspan></text>
        <text x="0" y="110" fill="#64748B">&#125;</text>
      </g>
    </g>
  </g>
  <rect x="0.75" y="0.75" width="1198.5" height="298.5" rx="18" fill="none" stroke="#1E293B" stroke-width="1.5"/>
</svg>
"""


def build_stats_svg(data: dict) -> str:
    u = data["data"]["user"]
    orig_repos = u["repositories"]["nodes"]
    orig_count = u["repositories"]["totalCount"]
    all_public_count = u.get("allPublic", {}).get("totalCount", orig_count)
    stars = sum(r.get("stargazerCount", 0) for r in orig_repos)

    cc = u["contributionsCollection"]
    cal = cc["contributionCalendar"]
    total_contrib = cal["totalContributions"]
    commits = cc["totalCommitContributions"]
    prs = cc["totalPullRequestContributions"]
    issues = cc["totalIssueContributions"]

    weeks = cal["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    active_days = sum(1 for d in days if d["contributionCount"] > 0)

    longest = cur = 0
    for d in days:
        if d["contributionCount"] > 0:
            cur += 1
            if cur > longest:
                longest = cur
        else:
            cur = 0

    active_streak = 0
    for i, d in enumerate(reversed(days)):
        if d["contributionCount"] > 0:
            active_streak += 1
        elif i == 0:
            continue
        else:
            break

    # Heatmap: last 28 weeks
    show_weeks = weeks[-28:]
    cell = 13
    gap = 4
    hm_x = 678
    hm_y = 66

    def heat_color(cnt: int) -> str:
        if cnt <= 0:
            return "#111B27"
        if cnt <= 2:
            return "#064E3B"
        if cnt <= 5:
            return "#047857"
        if cnt <= 12:
            return "#10B981"
        return "#34D399"

    cells = []
    for wi, w in enumerate(show_weeks):
        for di, d in enumerate(w["contributionDays"]):
            cx = hm_x + wi * (cell + gap)
            cy = hm_y + di * (cell + gap)
            fill = heat_color(d["contributionCount"])
            cells.append(
                f'<rect x="{cx}" y="{cy}" width="{cell}" height="{cell}" rx="3" fill="{fill}">'
                f'<title>{esc(d["date"])}: {d["contributionCount"]} contribution(s)</title></rect>'
            )
    cells_str = "\n  ".join(cells)

    updated = datetime.now(timezone.utc).strftime("%b %d, %Y")

    kpis = [
        ("TOTAL CONTRIBUTIONS", f"{total_contrib:,}", "#34D399", "last 12 months"),
        ("COMMITS", f"{commits:,}", "#F8FAFC", f"{prs} PRs · {issues} issues"),
        ("LONGEST STREAK", f"{longest} days", "#F8FAFC", f"active: {active_streak}d"),
        ("ACTIVE DAYS", f"{active_days}", "#F8FAFC", f"{orig_count} original · {all_public_count} public"),
    ]
    kpi_svg = []
    for i, (label, val, color, sub) in enumerate(kpis):
        col = i % 2
        row = i // 2
        x = 34 + col * 304
        y = 58 + row * 82
        kpi_svg.append(
            f'<g transform="translate({x}, {y})">'
            f'<rect x="0" y="0" width="288" height="70" rx="12" fill="#0D1520" stroke="#1E293B" stroke-width="1"/>'
            f'<text x="18" y="24" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" fill="#64748B" letter-spacing="1.2">{esc(label)}</text>'
            f'<text x="18" y="53" font-family="{FONT_SANS}" font-size="25" font-weight="800" fill="{color}" letter-spacing="-0.5">{esc(val)}</text>'
            f'<text x="270" y="52" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="#64748B">{esc(sub)}</text>'
            f'</g>'
        )
    kpi_str = "\n  ".join(kpi_svg)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="236" viewBox="0 0 1200 236" role="img" aria-label="GitHub Activity Stats for cherishgoyal">
  <defs>
    <linearGradient id="sbg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#070B10"/>
      <stop offset="100%" stop-color="#0C131C"/>
    </linearGradient>
  </defs>
  <rect x="0.75" y="0.75" width="1198.5" height="234.5" rx="16" fill="url(#sbg)" stroke="#1E293B" stroke-width="1.5"/>

  <text x="34" y="34" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="#34D399" letter-spacing="1.6">GITHUB ACTIVITY · @{USERNAME.upper()}</text>
  <text x="678" y="34" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" fill="#64748B" letter-spacing="1">CONTRIBUTION PULSE (LAST {len(show_weeks)} WEEKS)</text>
  <text x="1150" y="34" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="#475569">★ {stars} · updated {esc(updated)}</text>

  {kpi_str}

  <line x1="648" y1="58" x2="648" y2="206" stroke="#1E293B" stroke-width="1"/>
  {cells_str}

  <!-- Legend -->
  <g transform="translate(1013, 194)" font-family="{FONT_MONO}" font-size="10.5" fill="#64748B">
    <text x="0" y="10">Less</text>
    <rect x="32" y="0" width="11" height="11" rx="2.5" fill="#111B27"/>
    <rect x="47" y="0" width="11" height="11" rx="2.5" fill="#064E3B"/>
    <rect x="62" y="0" width="11" height="11" rx="2.5" fill="#047857"/>
    <rect x="77" y="0" width="11" height="11" rx="2.5" fill="#10B981"/>
    <rect x="92" y="0" width="11" height="11" rx="2.5" fill="#34D399"/>
    <text x="137" y="10" text-anchor="end">More</text>
  </g>
</svg>
"""


def build_languages_svg(data: dict) -> str:
    repos = data["data"]["user"]["repositories"]["nodes"]
    totals: dict[str, int] = {}
    colors: dict[str, str] = {}
    for r in repos:
        for edge in r["languages"]["edges"]:
            name = edge["node"]["name"]
            totals[name] = totals.get(name, 0) + edge["size"]
            colors[name] = edge["node"].get("color") or "#64748B"

    total_bytes = sum(totals.values()) or 1
    ordered = sorted(totals.items(), key=lambda kv: -kv[1])

    top_n = ordered[:5]
    other_bytes = sum(b for _, b in ordered[5:])
    if other_bytes > 0:
        top_n.append(("Other", other_bytes))
        colors["Other"] = "#475569"

    bar_x, bar_y, bar_w, bar_h = 34, 58, 1132, 16
    segments = []
    cur_x = bar_x
    for i, (name, size) in enumerate(top_n):
        w = (size / total_bytes) * bar_w
        if i == len(top_n) - 1:
            w = max(0.0, (bar_x + bar_w) - cur_x)
        segments.append(
            f'<rect x="{cur_x:.1f}" y="{bar_y}" width="{w:.1f}" height="{bar_h}" fill="{colors[name]}">'
            f'<title>{esc(name)}: {size / total_bytes * 100:.1f}%</title></rect>'
        )
        cur_x += w
    segments_str = "\n    ".join(segments)

    legend = []
    step_x = bar_w / max(len(top_n), 1)
    for i, (name, size) in enumerate(top_n):
        lx = bar_x + i * step_x
        pct = size / total_bytes * 100
        legend.append(
            f'<g transform="translate({lx:.1f}, 98)">'
            f'<circle cx="6" cy="-4" r="5" fill="{colors[name]}"/>'
            f'<text x="18" y="0" font-family="{FONT_SANS}" font-size="14" font-weight="600" fill="#E2E8F0">{esc(name)} '
            f'<tspan font-family="{FONT_MONO}" font-size="12.5" font-weight="500" fill="#94A3B8">{pct:.1f}%</tspan></text>'
            f'</g>'
        )
    legend_str = "\n  ".join(legend)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="128" viewBox="0 0 1200 128" role="img" aria-label="Language breakdown across original public repositories">
  <defs>
    <linearGradient id="lbg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#070B10"/>
      <stop offset="100%" stop-color="#0C131C"/>
    </linearGradient>
    <clipPath id="bar-clip">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="8"/>
    </clipPath>
  </defs>
  <rect x="0.75" y="0.75" width="1198.5" height="126.5" rx="16" fill="url(#lbg)" stroke="#1E293B" stroke-width="1.5"/>

  <text x="34" y="36" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="#34D399" letter-spacing="1.6">TOP LANGUAGES · ORIGINAL PUBLIC REPOSITORIES</text>
  <text x="1166" y="36" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="#64748B">{len(repos)} repos analyzed</text>

  <g clip-path="url(#bar-clip)">
    {segments_str}
  </g>
  {legend_str}
</svg>
"""


def build_footer_svg() -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="76" viewBox="0 0 1200 76" role="img" aria-label="Contact Cherish Goyal">
  <defs>
    <linearGradient id="fbg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#070B10"/>
      <stop offset="50%" stop-color="#0D1917"/>
      <stop offset="100%" stop-color="#070B10"/>
    </linearGradient>
    <linearGradient id="fline" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#10B981" stop-opacity="0"/>
      <stop offset="50%" stop-color="#10B981" stop-opacity="0.8"/>
      <stop offset="100%" stop-color="#10B981" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect x="0.75" y="0.75" width="1198.5" height="74.5" rx="14" fill="url(#fbg)" stroke="#1E293B" stroke-width="1.2"/>
  <rect x="120" y="1" width="960" height="2" fill="url(#fline)"/>
  <text x="600" y="36" text-anchor="middle" font-family="{FONT_SANS}" font-size="16" font-weight="700" fill="#F1F5F9">Let&#8217;s build something reliable together.</text>
  <text x="600" y="57" text-anchor="middle" font-family="{FONT_MONO}" font-size="12" fill="#6EE7B7">cherishgoyal754@gmail.com · cherishgoyal.github.io/portfolio</text>
</svg>
"""


def build_merged_prs_markdown(data: dict, max_rows: int = 10) -> tuple[str, int]:
    pr_nodes = data["data"]["user"].get("pullRequests", {}).get("nodes", [])
    public_prs = [p for p in pr_nodes if not p["repository"].get("isPrivate", False)]
    public_prs.sort(key=lambda p: p.get("mergedAt") or "", reverse=True)
    count = len(public_prs)
    shown = public_prs[:max_rows]

    if not shown:
        return "_No public merged pull requests yet._", 0

    lines = [
        "| Status | Repository | Pull Request | Diff | Merged |",
        "|---|---|---|---|---|",
    ]
    for p in shown:
        repo_name = p["repository"]["nameWithOwner"]
        repo_url = p["repository"]["url"]
        title = p["title"].replace("|", "\\|").strip()
        num = p["number"]
        url = p["url"]
        adds = p.get("additions", 0)
        dels = p.get("deletions", 0)
        merged_raw = p.get("mergedAt") or ""
        try:
            merged_fmt = datetime.fromisoformat(merged_raw.replace("Z", "+00:00")).strftime("%b %d, %Y")
        except ValueError:
            merged_fmt = merged_raw[:10]
        badge = "![Merged](https://img.shields.io/badge/MERGED-8957E5?style=flat-square)"
        lines.append(
            f"| {badge} | [{repo_name}]({repo_url}) | [#{num} — {title}]({url}) | `+{adds} / -{dels}` | {merged_fmt} |"
        )
    return "\n".join(lines), count


def update_readme_merged_prs(readme_path: Path, data: dict) -> bool:
    import re
    if not readme_path.exists():
        return False
    table_md, count = build_merged_prs_markdown(data)
    text = readme_path.read_text(encoding="utf-8")
    updated = re.sub(
        r"<!-- MERGED_PRS:START -->.*?<!-- MERGED_PRS:END -->",
        f"<!-- MERGED_PRS:START -->\n{table_md}\n<!-- MERGED_PRS:END -->",
        text,
        flags=re.DOTALL,
    )
    updated = re.sub(
        r"(https://img\.shields\.io/badge/Merged_PRs-)\d+(-8957E5)",
        rf"\g<1>{count}\g<2>",
        updated,
    )
    if updated != text:
        readme_path.write_text(updated, encoding="utf-8")
        return True
    return False


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-json", help="Read GraphQL payload from a local JSON file instead of calling the API")
    parser.add_argument("--out-dir", default="assets", help="Output directory for SVG files")
    parser.add_argument("--readme", default="README.md", help="README path for updating merged PR table")
    args = parser.parse_args()

    if args.input_json:
        raw = Path(args.input_json).read_text(encoding="utf-8")
        data = json.loads(raw[raw.index("{"):])
    else:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if not token:
            print("Missing GITHUB_TOKEN / GH_TOKEN", file=sys.stderr)
            return 1
        data = fetch_graphql(token)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    (out_dir / "banner.svg").write_text(build_banner_svg(), encoding="utf-8")
    (out_dir / "stats.svg").write_text(build_stats_svg(data), encoding="utf-8")
    (out_dir / "languages.svg").write_text(build_languages_svg(data), encoding="utf-8")
    (out_dir / "footer.svg").write_text(build_footer_svg(), encoding="utf-8")
    changed_readme = update_readme_merged_prs(Path(args.readme), data)
    print(f"Wrote 4 SVG assets to {out_dir} (README merged PRs updated: {changed_readme})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
