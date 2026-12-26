import json
import os
import urllib.request
from datetime import datetime, timezone

USERNAME = os.environ.get("GITHUB_OWNER", "anasibnemajbha-hash")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
EXTRA_REPOS = [
    "BlackScyth10101/MediTrack",
    "BlackScyth10101/GrantLens",
]

LANG_COLORS = {
    "Python": "#2dd4bf",
    "JavaScript": "#a855f7",
    "TypeScript": "#38bdf8",
    "C": "#60a5fa",
    "CSS": "#f472b6",
    "HTML": "#fb923c",
    "PowerShell": "#34d399",
    "Dockerfile": "#94a3b8",
    "Makefile": "#cbd5e1",
}


def gh_get(path):
    url = f"https://api.github.com/{path.lstrip('/')}"
    req = urllib.request.Request(url)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "profile-stats-generator")
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def collect_data():
    owned = gh_get(f"users/{USERNAME}/repos?per_page=100&type=owner")
    repo_names = {r["full_name"] for r in owned if not r.get("fork")}
    for extra in EXTRA_REPOS:
        repo_names.add(extra)

    try:
        events = gh_get(f"users/{USERNAME}/events/public?per_page=50")
        for ev in events:
            name = ev.get("repo", {}).get("name")
            if name:
                repo_names.add(name)
    except Exception:
        pass

    lang_bytes = {}
    for full_name in sorted(repo_names):
        if full_name.lower() == f"{USERNAME.lower()}/{USERNAME.lower()}":
            continue
        try:
            langs = gh_get(f"repos/{full_name}/languages")
            for lang, count in langs.items():
                if lang == "Batchfile":
                    continue
                lang_bytes[lang] = lang_bytes.get(lang, 0) + int(count)
        except Exception:
            continue

    total = sum(lang_bytes.values()) or 1
    sorted_langs = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)
    top_langs = [
        (name, round((cnt / total) * 100, 1), LANG_COLORS.get(name, "#38bdf8"))
        for name, cnt in sorted_langs[:6]
    ]
    return len(repo_names), len(lang_bytes), top_langs


def render_svg(repo_count, lang_count, top_langs):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    usable_width = 546 - 3 * max(0, len(top_langs) - 1)
    x_cursor = 0
    bar_rects = []
    used_w = 0
    for idx, (name, pct, color) in enumerate(top_langs):
        if idx == len(top_langs) - 1:
            seg_w = max(8, usable_width - used_w)
        else:
            seg_w = max(8, round((pct / 100.0) * usable_width))
        used_w += seg_w
        bar_rects.append(
            f'<rect x="{x_cursor}" y="0" width="{seg_w}" height="12" rx="3" fill="{color}"/>'
        )
        x_cursor += seg_w + 3

    legend_items = []
    for idx, (name, pct, color) in enumerate(top_langs):
        col = idx % 3
        row = idx // 3
        lx = col * 180
        ly = 34 + row * 28
        legend_items.append(
            f'<circle cx="{lx + 6}" cy="{ly - 4}" r="4.5" fill="{color}"/>'
            f'<text x="{lx + 18}" y="{ly}" fill="#cbd5e1" font-size="12.5" class="mono">{name} {pct}%</text>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 200" width="1200" height="200" role="img" aria-label="Live GitHub Experience Telemetry">
  <defs>
    <linearGradient id="stBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0b101b"/>
      <stop offset="100%" stop-color="#060911"/>
    </linearGradient>
    <style>
      .sans {{ font-family: ui-sans-serif, -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
    </style>
  </defs>
  <rect x="1.5" y="1.5" width="1197" height="197" rx="14" fill="url(#stBg)" stroke="#233044" stroke-width="1.4"/>

  <!-- Left Panel: Experience Summary -->
  <text x="34" y="38" fill="#38bdf8" font-size="12" font-weight="700" class="mono">TELEMETRY // LIVE REPOSITORY SYNC</text>
  <text x="34" y="68" fill="#f8fafc" font-size="22" font-weight="800" class="sans">Coding Experience Across GitHub</text>

  <g transform="translate(34, 92)">
    <rect width="152" height="74" rx="10" fill="#0f172a" stroke="#1e2d42"/>
    <text x="16" y="34" fill="#67e8f9" font-size="24" font-weight="800" class="mono">{repo_count}</text>
    <text x="16" y="56" fill="#94a3b8" font-size="11.5" class="mono">Active Projects</text>

    <rect x="168" width="152" height="74" rx="10" fill="#0f172a" stroke="#1e2d42"/>
    <text x="184" y="34" fill="#2dd4bf" font-size="24" font-weight="800" class="mono">{lang_count}</text>
    <text x="184" y="56" fill="#94a3b8" font-size="11.5" class="mono">Languages Used</text>

    <rect x="336" width="174" height="74" rx="10" fill="#0f172a" stroke="#1e2d42"/>
    <text x="352" y="34" fill="#c4b5fd" font-size="16" font-weight="800" class="mono">C · Py · TS · JS</text>
    <text x="352" y="56" fill="#94a3b8" font-size="11.5" class="mono">Core Stack</text>
  </g>

  <line x1="585" y1="26" x2="585" y2="174" stroke="#1e293b" stroke-width="1"/>

  <!-- Right Panel: Language Breakdown -->
  <text x="620" y="38" fill="#2dd4bf" font-size="12" font-weight="700" class="mono">LANGUAGES USED SO FAR (BY CODE VOLUME)</text>
  <text x="1166" y="38" text-anchor="end" fill="#64748b" font-size="11" class="mono">Synced {now}</text>

  <g transform="translate(620, 62)">
    <rect width="546" height="12" rx="4" fill="#172033"/>
    {''.join(bar_rects)}
    <g transform="translate(0, 18)">
      {''.join(legend_items)}
    </g>
  </g>
</svg>
'''
    os.makedirs("assets", exist_ok=True)
    with open("assets/live-stats.svg", "w", encoding="utf-8") as f:
        f.write(svg)


if __name__ == "__main__":
    repos, langs, top = collect_data()
    render_svg(repos, langs, top)
    print(f"Generated assets/live-stats.svg ({repos} repos, {langs} languages)")
