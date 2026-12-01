#!/usr/bin/env python3
"""
GitHub Profile README Card Generator
For: Veenbreeze (Victor_io)
Generates animated SVG cards into profile/cards/
"""

import os, json, math, random, re, base64, urllib.request
from pathlib import Path
from html.parser import HTMLParser

# ── Config ─────────────────────────────────────────────────────────────────
USERNAME   = "Veenbreeze"
FULL_NAME  = "Victor_io"
LOCATION   = "Makongo, Dar es Salaam 🇹🇿"
COLLEGE    = "Self-taught · Building since 2022"
LEARNING   = "System Design · Cloud (AWS) · DevOps"
BIO        = "Versatile full-stack developer | PHP, MySQL, Django, TypeScript, React & modern web systems"
WEBSITE    = "https://veenbreeze.netlify.app/"
PORTFOLIO  = "https://victor-io-solution.vercel.app/"

ROLES = [
    "Full-Stack Developer",
    "Django · React · TypeScript",
    "PHP · MySQL · REST APIs",
    "Open Source Enthusiast",
]

SKILLS = ["TypeScript","React","Django","Python","PHP","MySQL","Node.js","TailwindCSS",
          "Git","Docker","REST APIs","PostgreSQL","Next.js","Redis","Linux","Figma",
          "FastAPI","GraphQL","MongoDB","AWS","CI/CD","Vite","Prisma","Jest",
          "WebSockets","Nginx","Supabase","Vercel","Railway","SQLite","Bootstrap","Redux"]

PROJECTS = [
    {"name":"abode-harmony-83","desc":"React & TypeScript property management system for landlords & tenants",
     "lang":"TypeScript","tech":["React","TypeScript","Tailwind"],"url":"https://github.com/Veenbreeze/abode-harmony-83","color":"#FF8A3D"},
    {"name":"wi-fi-in-tanzania","desc":"Platform to find Wi-Fi hotspots & relaxation spots across Tanzania",
     "lang":"TypeScript","tech":["TypeScript","React","Maps API"],"url":"https://github.com/Veenbreeze/wi-fi-in-tanzania","color":"#FFD45C"},
    {"name":"certifywell","desc":"Online Examination Portal — manage exams, students & results (PHP/MySQL)",
     "lang":"JavaScript","tech":["PHP","MySQL","JavaScript"],"url":"https://github.com/Veenbreeze/certifywell","color":"#8FD694"},
    {"name":"hospital-system","desc":"Meditrack — healthcare platform for patient care & medication tracking",
     "lang":"Python","tech":["Python","Django","PostgreSQL"],"url":"https://github.com/Veenbreeze/hospital-system","color":"#FF9EB1"},
]

LINKS = [
    {"label":"GitHub",        "url":f"https://github.com/{USERNAME}", "icon":"github"},
    {"label":"Repositories",  "url":f"https://github.com/{USERNAME}?tab=repositories", "icon":"github"},
    {"label":"Website",       "url":WEBSITE, "icon":"firefox"},
    {"label":"Portfolio",     "url":PORTFOLIO, "icon":"firefox"},
    {"label":"Roadmap",       "url":"https://code-roadmap-five.vercel.app/", "icon":"firefox"},
    {"label":"Instagram",     "url":"https://instagram.com/veenbreeze_17", "icon":"instagram"},
    {"label":"TikTok",        "url":"https://tiktok.com/@veenbreeze_17", "icon":"tiktok"},
]

STATIC = os.environ.get("STATIC", "0") == "1"

# ── Palette ────────────────────────────────────────────────────────────────
BG       = "#0F1012"
BORDER   = "#26292E"
TEXT     = "#F3EEE6"
MUTED    = "#A29C94"
TANG     = "#FF8A3D"
BUTTER   = "#FFD45C"
SAGE     = "#8FD694"
BLUSH    = "#FF9EB1"

# ── Paths ──────────────────────────────────────────────────────────────────
ROOT   = Path(__file__).parent
CARDS  = ROOT / "cards"
ICONS  = ROOT / "icons.json"
FONT_DIR = ROOT / "assets" / "fonts"
CARDS.mkdir(exist_ok=True)

# ── GitHub API ─────────────────────────────────────────────────────────────
TOKEN = os.environ.get("GITHUB_TOKEN","")

def gh_query(query: str) -> dict:
    if not TOKEN:
        print("GITHUB_TOKEN is not set; using explicitly labelled sample data.")
        return {}
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            result = json.loads(r.read())
        if result.get("errors"):
            print(f"GitHub GraphQL errors: {result['errors']}")
        return result
    except Exception as e:
        print(f"GraphQL error: {e}")
        return {}

def gh_rest(path: str) -> dict:
    if not TOKEN:
        return {}
    req = urllib.request.Request(
        f"https://api.github.com/{path}",
        headers={"Authorization": f"bearer {TOKEN}", "Accept": "application/vnd.github+json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.loads(r.read())
    except Exception as e:
        print(f"GitHub REST error for {path}: {e}")
        return {}

def fetch_data() -> dict:
    q = f"""
    {{
      user(login: "{USERNAME}") {{
        name followers{{totalCount}} following{{totalCount}}
        repositories(first:100, ownerAffiliations:[OWNER]) {{
          totalCount
          nodes {{
            stargazerCount
            languages(first:20, orderBy:{{field:SIZE, direction:DESC}}) {{
              edges {{ size node {{ name }} }}
            }}
          }}
        }}
        contributionsCollection {{
          totalCommitContributions
          totalPullRequestContributions
          totalIssueContributions
          contributionCalendar {{
            totalContributions
            weeks {{
              contributionDays {{ contributionCount date weekday }}
            }}
          }}
        }}
        repositoriesContributedTo(first:1){{ totalCount }}
        createdAt
      }}
    }}
    """
    raw = gh_query(q)
    u = raw.get("data", {}).get("user", {}) if raw else {}
    if not u:
        # Sample / fallback data
        sample = {
            "name": FULL_NAME,
            "followers": 24,
            "following": 27,
            "repos": 43,
            "stars": 7,
            "commits": 480,
            "prs": 18,
            "issues": 12,
            "contributed_to": 8,
            "account_years": 2,
            "yearly_contributions": 320,
            "calendar": sample_calendar(),
            "languages": {"TypeScript":45,"Python":28,"PHP":15,"JavaScript":8,"Other":4},
            "sample_data": True,
        }
        sample.update(fetch_achievements())
        return sample
    cc = u.get("contributionsCollection", {})
    cal = cc.get("contributionCalendar", {})
    repos = u.get("repositories", {}).get("nodes", [])
    stars = sum(r.get("stargazerCount", 0) for r in repos)
    langs: dict[str,int] = {}
    for r in repos:
        for edge in r.get("languages", {}).get("edges", []):
            language = edge.get("node", {}).get("name")
            size = edge.get("size", 0)
            if language and isinstance(size, int):
                langs[language] = langs.get(language, 0) + size
    import datetime
    created = u.get("createdAt","2022-01-01")[:4]
    years = max(1, datetime.datetime.now().year - int(created))
    result = {
        "name": u.get("name") or FULL_NAME,
        "followers": u.get("followers",{}).get("totalCount",0),
        "following": u.get("following",{}).get("totalCount",0),
        "repos": u.get("repositories",{}).get("totalCount",0),
        "stars": stars,
        "commits": cc.get("totalCommitContributions",0),
        "prs": cc.get("totalPullRequestContributions",0),
        "issues": cc.get("totalIssueContributions",0),
        "contributed_to": u.get("repositoriesContributedTo",{}).get("totalCount",0),
        "account_years": years,
        "yearly_contributions": cal.get("totalContributions",0),
        "calendar": cal.get("weeks",[]),
        "languages": langs,
        "sample_data": False,
    }
    result.update(fetch_achievements())
    return result

def sample_calendar():
    import datetime
    weeks = []
    today = datetime.date.today()
    start = today - datetime.timedelta(days=today.weekday(), weeks=52)
    rng = random.Random(171261230)
    for w in range(53):
        days = []
        for d in range(7):
            dt = start + datetime.timedelta(weeks=w, days=d)
            cnt = rng.choices([0,1,2,4,6,9],[40,20,15,12,8,5])[0] if dt <= today else 0
            days.append({"contributionCount": cnt, "date": str(dt), "weekday": d})
        weeks.append({"contributionDays": days})
    return weeks

def fetch_achievements() -> dict:
    class AchievementParser(HTMLParser):
        def __init__(self):
            super().__init__()
            self.values = []

        def handle_starttag(self, tag, attrs):
            for key, value in attrs:
                if key in {"alt", "title", "aria-label", "data-testid"} and value:
                    self.values.append(value)

        def handle_data(self, data):
            if data.strip():
                self.values.append(data.strip())

    url = f"https://github.com/{USERNAME}?tab=achievements"
    request = urllib.request.Request(url, headers={"User-Agent": "Veenbreeze-profile-card-renderer"})
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            parser = AchievementParser()
            parser.feed(response.read().decode("utf-8", errors="replace"))
    except Exception as error:
        print(f"Could not fetch GitHub achievements: {error}")
        return {"achievements": [], "achievements_available": False}

    known_names = (
        "Pair Extraordinaire", "Quickdraw", "YOLO", "Pull Shark",
        "Galaxy Brain", "Starstruck", "Public Sponsor", "Mars 2020",
    )
    page_text = " ".join(parser.values)
    achievements = []
    for name in known_names:
        match = re.search(
            rf"{re.escape(name)}(?:[^A-Za-z0-9]{{0,20}}(?:x|tier\s*)?(\d+))?",
            page_text,
            re.IGNORECASE,
        )
        if match:
            tier = f"x{match.group(1)}" if match.group(1) else None
            achievements.append({"name": name, "tier": tier})
    return {"achievements": achievements, "achievements_available": True}

# ── Icon loading ───────────────────────────────────────────────────────────
def load_icons() -> dict:
    if ICONS.exists():
        return json.loads(ICONS.read_text())
    # Minimal built-in fallbacks (paths from simple-icons)
    fallback = {
        "typescript": "M1.125 0C.502 0 0 .502 0 1.125v21.75C0 23.498.502 24 1.125 24h21.75c.623 0 1.125-.502 1.125-1.125V1.125C24 .502 23.498 0 22.875 0zm17.363 9.75c.612 0 1.154.037 1.627.111a6.38 6.38 0 0 1 1.306.34v2.458a3.95 3.95 0 0 0-.643-.361 5.093 5.093 0 0 0-.717-.26 5.453 5.453 0 0 0-1.426-.2c-.3 0-.573.028-.819.086a2.1 2.1 0 0 0-.623.242c-.17.104-.3.229-.393.374a.888.888 0 0 0-.14.49c0 .196.053.373.156.529.104.156.252.304.443.444s.423.276.696.41c.273.135.582.274.926.416.47.197.892.407 1.266.628.374.222.695.473.963.753.268.279.472.598.614.957.142.359.214.776.214 1.253 0 .657-.125 1.21-.373 1.656a3.033 3.033 0 0 1-1.012 1.085 4.38 4.38 0 0 1-1.487.596c-.566.12-1.163.18-1.79.18a9.916 9.916 0 0 1-1.84-.164 5.544 5.544 0 0 1-1.512-.493v-2.63a5.033 5.033 0 0 0 3.237 1.2c.333 0 .624-.03.872-.09.249-.06.456-.144.623-.25.166-.108.29-.234.373-.38a1.023 1.023 0 0 0-.074-1.089 2.12 2.12 0 0 0-.537-.5 5.597 5.597 0 0 0-.807-.444 27.72 27.72 0 0 0-1.007-.436c-.918-.383-1.602-.852-2.053-1.405-.45-.553-.676-1.222-.676-2.005 0-.614.123-1.141.369-1.582.246-.441.58-.804 1.004-1.089a4.494 4.494 0 0 1 1.47-.629 7.536 7.536 0 0 1 1.77-.201zm-15.113.188h9.563v2.166H9.506v9.646H6.789v-9.646H3.375z",
        "react": "M14.23 12.004a2.236 2.236 0 0 1-2.235 2.236 2.236 2.236 0 0 1-2.236-2.236 2.236 2.236 0 0 1 2.235-2.236 2.236 2.236 0 0 1 2.236 2.236zm2.648-10.69c-1.346 0-3.107.96-4.888 2.622-1.78-1.653-3.542-2.602-4.887-2.602-.41 0-.783.093-1.106.278-1.375.793-1.683 3.264-.973 6.365C1.98 8.917 0 10.42 0 12.004c0 1.59 1.99 3.097 5.043 4.03-.704 3.113-.39 5.588.988 6.38.32.187.69.275 1.102.275 1.345 0 3.107-.96 4.888-2.624 1.78 1.654 3.542 2.603 4.887 2.603.41 0 .783-.09 1.106-.275 1.374-.792 1.683-3.263.973-6.365C22.02 15.096 24 13.59 24 12.004c0-1.59-1.99-3.097-5.043-4.032.704-3.11.39-5.587-.988-6.38-.318-.184-.688-.277-1.092-.278zm-.005 1.09c.734 0 1.199.74 1.199 1.52 0 .506-.114 1.058-.27 1.629l-.03.13c-.473-.09-.987-.16-1.526-.21a19.337 19.337 0 0 0-.985-1.52 7.47 7.47 0 0 1 1.612-.55zm-9.54.03a7.344 7.344 0 0 1 1.61.55c-.343.5-.67 1.012-.982 1.519a19.03 19.03 0 0 0-1.527.213c-.157-.573-.27-1.127-.27-1.635 0-.782.464-1.517 1.17-1.647zm4.782 1.044c.367.52.717 1.062 1.04 1.635-.332.02-.67.034-1.012.034-.343 0-.683-.013-1.015-.035.325-.572.675-1.113 1.04-1.635zm0 2.19c.49 0 .97.021 1.44.057a12.74 12.74 0 0 1 .662 1.182c.21.42.396.843.57 1.264-.174.42-.36.845-.57 1.265a12.74 12.74 0 0 1-.663 1.183c-.47.036-.95.057-1.44.057-.49 0-.97-.021-1.44-.057a12.743 12.743 0 0 1-.662-1.183 12.98 12.98 0 0 1-.57-1.265 12.743 12.743 0 0 1 .57-1.264c.21-.421.395-.845.662-1.182.47-.036.95-.057 1.44-.057zm3.44.595c.52.173 1.01.374 1.46.602.46.228.882.479 1.26.75-.074.502-.19 1.01-.345 1.516-.383-.142-.797-.277-1.228-.4a19.355 19.355 0 0 0-.524-1.23 19.335 19.335 0 0 0-.623-1.238zm-6.88 0c-.22.4-.432.814-.622 1.237a19.35 19.35 0 0 0-.524 1.23 14.822 14.822 0 0 0-1.228.4 12.42 12.42 0 0 1-.346-1.516c.378-.27.8-.521 1.26-.75.45-.228.94-.43 1.46-.6zm9.624 2.72c.44.147.843.308 1.21.483.366.175.695.364.985.567-.29.202-.619.391-.985.567-.367.175-.77.336-1.21.482a19.35 19.35 0 0 0-.413-1.55c.14-.182.278-.368.413-.55zm-12.37 0c.136.182.274.368.413.55a19.35 19.35 0 0 0-.413 1.55 14.82 14.82 0 0 1-1.21-.483 7.345 7.345 0 0 1-.985-.567c.29-.202.619-.392.985-.567.367-.175.77-.336 1.21-.483zm-1.273 3.92c.09.503.202 1.006.345 1.516.383-.142.797-.277 1.228-.4.173-.422.35-.83.524-1.23a19.65 19.65 0 0 0 .622-1.238c.19-.427.4-.843.622-1.237.173.414.35.83.524 1.23.157.397.33.793.513 1.183-.43.123-.844.258-1.228.4a12.42 12.42 0 0 0-.345 1.516c-.378-.27-.8-.521-1.26-.75-.45-.228-.94-.43-1.46-.6zm10.59 1.03a19.35 19.35 0 0 1-.413 1.55c.136-.182.274-.368.413-.55.136.182.274.368.413.55a19.335 19.335 0 0 1-.413-1.55zm-7.853-.09c-.173.422-.35.83-.524 1.23a19.335 19.335 0 0 1-.622 1.238c.173-.414.35-.83.524-1.23.157-.397.33-.793.512-1.182.183.39.356.785.513 1.182.173.4.35.808.524 1.23a19.335 19.335 0 0 1-.622-1.237 19.65 19.65 0 0 1-.524-1.23zm3.44.595c.332.572.682 1.113 1.04 1.635.343.5.698 1.013 1.04 1.635-.367-.52-.717-1.062-1.04-1.635-.343-.5-.698-1.013-1.04-1.635zm-1.98 0c-.343.5-.697 1.013-1.04 1.635-.333.573-.682 1.113-1.04 1.635.343-.5.697-1.013 1.04-1.635.343-.5.697-1.013 1.04-1.635zm4.782 1.044c.47-.036.95-.057 1.44-.057.49 0 .97.021 1.44.057a12.743 12.743 0 0 1 .662 1.183c-.49-.036-.97-.057-1.44-.057-.49 0-.97.021-1.44.057a12.74 12.74 0 0 1-.662-1.183zm-7.564 0c-.47.036-.95.057-1.44.057-.49 0-.97-.021-1.44-.057a12.743 12.743 0 0 1-.662-1.183c.49.036.97.057 1.44.057.49 0 .97-.021 1.44-.057.21.4.42.794.662 1.183zm3.782 2.19c-.367-.52-.717-1.062-1.04-1.635.332.573.682 1.113 1.04 1.635zm0 0c.343-.5.697-1.013 1.04-1.635-.333.572-.682 1.113-1.04 1.635zm-4.782-1.044c-.49.036-.97.057-1.44.057-.49 0-.97-.021-1.44-.057.344-.5.698-1.013 1.04-1.635.47.036.95.057 1.44.057zm0 0c.343.5.697 1.013 1.04 1.635-.49-.036-.97-.057-1.44-.057-.49 0-.97.021-1.44.057.344-.5.698-1.013 1.04-1.635zm7.564 0c.49.036.97.057 1.44.057.49 0 .97-.021 1.44-.057-.343.5-.697 1.013-1.04 1.635-.47-.036-.95-.057-1.44-.057zm0 0c-.343.5-.697 1.013-1.04 1.635.49-.036.97-.057 1.44-.057.49 0 .97.021 1.44.057-.343-.5-.697-1.013-1.04-1.635z",
        "python": "M11.914 0C5.82 0 6.2 2.656 6.2 2.656l.007 2.752h5.814v.826H3.9S0 5.789 0 11.969c0 6.18 3.403 5.959 3.403 5.959h2.03v-2.867s-.109-3.4 3.345-3.4h5.766s3.234.052 3.234-3.126V3.368S18.28 0 11.914 0zm-3.21 1.928a1.038 1.038 0 0 1 1.036 1.04 1.038 1.038 0 0 1-1.037 1.038A1.038 1.038 0 0 1 7.666 2.97a1.038 1.038 0 0 1 1.038-1.042z M12.086 24c6.094 0 5.714-2.656 5.714-2.656l-.007-2.752h-5.814v-.826h8.121S24 18.211 24 12.031c0-6.18-3.403-5.959-3.403-5.959h-2.03v2.867s.109 3.4-3.345 3.4H9.456s-3.234-.052-3.234 3.126v5.167S5.72 24 12.086 24zm3.21-1.928a1.038 1.038 0 0 1-1.036-1.04 1.038 1.038 0 0 1 1.037-1.038 1.038 1.038 0 0 1 1.037 1.037 1.038 1.038 0 0 1-1.038 1.041z",
        "django": "M11.5 0h1v7.5H11.5V0zm0 0M0 7.5h24v1H0v-1zm0 0",
        "php": "M7.579 5.979c-.248 0-.45.101-.607.303-.156.202-.234.49-.234.864 0 .374.078.661.234.864.156.202.359.303.607.303.249 0 .452-.101.608-.303.157-.202.235-.49.235-.864 0-.374-.078-.661-.235-.864-.156-.202-.359-.303-.608-.303zm0 0",
        "mysql": "M16.405 5.501c-.115 0-.193.014-.274.033v.013h.014c.054.104.146.18.214.273.054.107.1.214.154.32l.014-.015c.094-.066.14-.172.14-.333-.04-.047-.046-.094-.08-.14-.04-.067-.126-.1-.182-.151zm-.695.016c-.062.02-.106.063-.157.1-.062.04-.11.095-.151.146-.066.078-.13.17-.173.263.054.027.1.07.16.07.077 0 .146-.018.213-.063.062-.04.123-.107.173-.17.044-.076.063-.16.063-.25a.483.483 0 0 0-.013-.062.37.37 0 0 0-.115-.034zm0 0",
        "nodejs": "M11.998 24c-.321 0-.641-.084-.924-.247L8.19 22.187c-.437-.244-.224-.331-.08-.38.645-.223.775-.273 1.462-.663.072-.04.166-.024.24.015l2.206 1.31c.08.045.195.045.27 0l8.595-4.963c.08-.045.13-.134.13-.224V6.715c0-.09-.05-.18-.13-.22L12.27 1.52c-.08-.046-.196-.046-.27 0L3.405 6.49c-.08.046-.134.136-.134.225v9.925c0 .09.054.179.134.224l2.355 1.36c1.279.64 2.062-.114 2.062-.868V7.19c0-.14.11-.248.248-.248h1.082c.135 0 .246.108.246.248v10.17c0 1.699-.926 2.676-2.538 2.676-.494 0-.884 0-1.97-.537L2.868 18.19A1.85 1.85 0 0 1 2 16.59V6.715a1.84 1.84 0 0 1 .924-1.596L11.52.148a1.924 1.924 0 0 1 1.852 0L21.97 5.12a1.84 1.84 0 0 1 .924 1.596v9.874a1.84 1.84 0 0 1-.924 1.596l-8.598 4.964c-.28.16-.6.244-.925.244-.003 0 .003 0 0 0zm2.666-6.858c-3.766 0-4.553-1.73-4.553-3.179 0-.134.108-.248.247-.248h1.103c.124 0 .226.09.247.21.168 1.137.669 1.71 2.956 1.71 1.82 0 2.591-.41 2.591-1.372 0-.554-.22-.965-3.034-1.242-2.354-.232-3.81-.752-3.81-2.634 0-1.737 1.465-2.772 3.92-2.772 2.757 0 4.123.957 4.293 3.01a.252.252 0 0 1-.065.19.249.249 0 0 1-.184.077h-1.11a.248.248 0 0 1-.24-.195c-.268-1.19-.924-1.573-2.694-1.573-1.985 0-2.215.69-2.215 1.206 0 .626.273.808 2.942 1.161 2.64.351 3.9.847 3.9 2.701-.003 1.879-1.567 2.95-4.294 2.95zm0 0",
        "git": "M23.546 10.93L13.067.452c-.604-.603-1.582-.603-2.188 0L8.708 2.627l2.76 2.76c.645-.215 1.379-.07 1.889.441.516.515.658 1.258.438 1.9l2.658 2.66c.645-.223 1.387-.078 1.9.435.721.72.721 1.884 0 2.604-.719.719-1.881.719-2.6 0-.539-.541-.674-1.337-.404-1.996L12.86 8.955v6.525c.176.086.342.203.488.348.713.721.713 1.883 0 2.6-.719.721-1.889.721-2.609 0-.719-.719-.719-1.879 0-2.598.182-.18.387-.316.605-.406V8.835c-.217-.091-.424-.222-.6-.401-.545-.545-.676-1.342-.396-2.009L7.636 3.7.45 10.881c-.6.605-.6 1.584 0 2.189l10.48 10.477c.604.604 1.582.604 2.186 0l10.43-10.43c.605-.603.605-1.582 0-2.187",
        "docker": "M13.983 11.078h2.119a.186.186 0 0 0 .186-.185V9.006a.186.186 0 0 0-.186-.186h-2.119a.185.185 0 0 0-.185.185v1.888c0 .102.083.185.185.185m-2.954-5.43h2.118a.186.186 0 0 0 .186-.186V3.574a.186.186 0 0 0-.186-.185h-2.118a.185.185 0 0 0-.185.185v1.888c0 .102.082.185.185.185m0 2.716h2.118a.187.187 0 0 0 .186-.186V6.29a.186.186 0 0 0-.186-.185h-2.118a.185.185 0 0 0-.185.185v1.887c0 .102.082.185.185.186m-2.93 0h2.12a.186.186 0 0 0 .184-.186V6.29a.185.185 0 0 0-.185-.185H8.1a.185.185 0 0 0-.185.185v1.887c0 .102.083.185.185.186m-2.964 0h2.119a.186.186 0 0 0 .185-.186V6.29a.185.185 0 0 0-.185-.185H5.136a.186.186 0 0 0-.186.185v1.887c0 .102.084.185.186.186m5.893 2.715h2.118a.186.186 0 0 0 .186-.185V9.006a.186.186 0 0 0-.186-.186h-2.118a.185.185 0 0 0-.185.185v1.888c0 .102.082.185.185.185m-2.93 0h2.12a.185.185 0 0 0 .184-.185V9.006a.185.185 0 0 0-.184-.186h-2.12a.185.185 0 0 0-.185.185v1.888c0 .102.083.185.185.185m-2.964 0h2.119a.185.185 0 0 0 .185-.185V9.006a.185.185 0 0 0-.185-.186h-2.12a.186.186 0 0 0-.186.186v1.887c0 .102.084.185.186.185m-2.92 0h2.12a.186.186 0 0 0 .184-.185V9.006a.185.185 0 0 0-.184-.186h-2.12a.185.185 0 0 0-.185.185v1.888c0 .102.083.185.185.185M23.763 9.89c-.065-.051-.672-.51-1.954-.51-.338.001-.676.03-1.01.087-.248-1.7-1.653-2.53-1.716-2.566l-.344-.199-.226.327c-.284.438-.49.922-.612 1.43-.23.97-.09 1.882.403 2.661-.595.332-1.55.413-1.744.42H.751a.751.751 0 0 0-.75.748 11.376 11.376 0 0 0 .692 4.062c.545 1.428 1.355 2.48 2.41 3.124 1.18.723 3.1 1.137 5.275 1.137.983.003 1.963-.086 2.93-.266a12.248 12.248 0 0 0 3.823-1.389c.98-.567 1.86-1.288 2.61-2.136 1.252-1.418 1.998-2.997 2.553-4.4h.221c1.372 0 2.215-.549 2.68-1.009.309-.293.55-.65.707-1.046l.098-.288Z",
        "tailwindcss": "M12.001 4.8c-3.2 0-5.2 1.6-6 4.8 1.2-1.6 2.6-2.2 4.2-1.8.913.228 1.565.89 2.288 1.624C13.666 10.618 15.027 12 18.001 12c3.2 0 5.2-1.6 6-4.8-1.2 1.6-2.6 2.2-4.2 1.8-.913-.228-1.565-.89-2.288-1.624C16.337 6.182 14.976 4.8 12.001 4.8zm-6 7.2c-3.2 0-5.2 1.6-6 4.8 1.2-1.6 2.6-2.2 4.2-1.8.913.228 1.565.89 2.288 1.624 1.177 1.194 2.538 2.576 5.512 2.576 3.2 0 5.2-1.6 6-4.8-1.2 1.6-2.6 2.2-4.2 1.8-.913-.228-1.565-.89-2.288-1.624C10.337 13.382 8.976 12 6.001 12z",
        "postgresql": "M17.128 0a10.134 10.134 0 0 0-2.755.403l-.063.02A10.922 10.922 0 0 0 12.6.258C11.422.148 10.558.42 9.9.75l-.082.045A11.558 11.558 0 0 0 7.88.628c-.598.028-1.14.182-1.618.419A11.337 11.337 0 0 0 4.14.699C2.166.73.602 1.709.455 3.426c-.056.655.09 1.237.337 1.737a7.167 7.167 0 0 0-.093.4C.527 6.368.5 7.263.635 8.726c.075.822.202 1.602.37 2.293.096.39.199.747.308 1.055.028.078.056.154.084.228-.455.546-.816 1.168-1.012 1.86-.405 1.432-.186 3.044.967 4.552C1.95 19.634 3.291 20.504 5.1 20.504c.71 0 1.37-.165 1.961-.44l.038-.02c.08-.04.16-.082.237-.124.498.185 1.027.272 1.571.272.586 0 1.172-.116 1.734-.322.526.338 1.117.52 1.728.52.558 0 1.093-.15 1.558-.417.5.267 1.034.42 1.577.42.57 0 1.148-.165 1.642-.473.527.264 1.082.42 1.636.42 1.044 0 2.025-.498 2.763-1.254a6.572 6.572 0 0 0 .651-.944C23.439 18.159 24 16.59 24 14.57c0-1.436-.316-2.649-.865-3.567A5.933 5.933 0 0 0 23.3 9.9c.052-.368.08-.747.072-1.142-.018-.905-.218-1.761-.54-2.464.077-.325.126-.65.14-.98.038-.855-.143-1.627-.464-2.236C21.597.448 19.933-.03 17.128 0zM12 2a9.98 9.98 0 0 1 10 9.998c0 5.52-4.472 9.998-9.998 9.998C6.48 21.996 2 17.516 2 11.998 2 6.48 6.48 2 12 2z",
        "linux": "M11.37.828C9.218.818 7.145 1.98 5.9 3.78c-.01.013-.01.03-.02.043a7.802 7.802 0 0 0-1.42 4.496c0 1.805.6 3.5 1.63 4.886.064.084.13.167.198.249.248.3.516.584.803.845C8.44 15.498 9.59 16.46 10.7 17.4c.37.31.73.63 1.09.95l.56.49c.4.35.58 1.058.65 1.608-.27 2.17-.67 3.42-1.09 4.56-.16.42.1.74.49.5.21-.12.41-.26.59-.42.5-.45.78-1.03.9-1.65.11.56.14 1.11.37 1.65.47 1.1 1.44 1.75 2.72 1.75 1.94 0 2.95-1.38 2.95-3.07 0-.79-.22-1.56-.6-2.23.42-.67.65-1.44.65-2.21 0-.64-.14-1.26-.41-1.82.37-.69.57-1.47.57-2.25 0-1.26-.46-2.42-1.22-3.3-.54-.62-1.21-1.08-1.97-1.33-.08-.03-.16-.06-.25-.09a5.47 5.47 0 0 0-1.6-.23c-.32 0-.63.03-.93.09A5.14 5.14 0 0 0 13.6 11.5c-.34-.21-.7-.38-1.09-.49-.18-.05-.36-.09-.55-.12-.58-.09-1.21-.05-1.84.14a5.24 5.24 0 0 0-1.73.89 5.17 5.17 0 0 0-1.4 1.73c-.25.5-.4 1.05-.44 1.63a5.23 5.23 0 0 0 .18 1.73c-.14.21-.25.43-.34.66-.19.5-.27 1.02-.25 1.56.02.72.21 1.42.57 2.03-.38.67-.6 1.44-.6 2.23 0 1.69 1.01 3.07 2.95 3.07 1.28 0 2.25-.65 2.72-1.75.23-.54.26-1.09.37-1.65.12.62.4 1.2.9 1.65.18.16.38.3.59.42.39.24.65-.08.49-.5-.42-1.14-.82-2.39-1.09-4.56.07-.55.25-1.258.65-1.608l.56-.49c.36-.32.72-.64 1.09-.95 1.11-.94 2.26-1.902 3.59-3.096.287-.261.555-.545.803-.845.068-.082.134-.165.198-.249A8.272 8.272 0 0 0 20.54 8.32a7.797 7.797 0 0 0-1.42-4.496c-.01-.013-.01-.03-.02-.043C17.86 1.98 15.782.818 13.63.828H11.37z",
        "github": "M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12",
        "leetcode": "M13.483 0a1.374 1.374 0 0 0-.961.438L7.116 6.226l-3.854 4.126a5.266 5.266 0 0 0-1.209 2.104 5.35 5.35 0 0 0-.125.513 5.527 5.527 0 0 0 .062 2.362 5.83 5.83 0 0 0 .349 1.017 5.938 5.938 0 0 0 1.271 1.818l4.277 4.193.039.038c2.248 2.165 5.852 2.133 8.063-.074l2.396-2.392c.54-.54.54-1.414.003-1.955a1.378 1.378 0 0 0-1.951-.003l-2.396 2.392a3.021 3.021 0 0 1-4.205.038l-.02-.019-4.276-4.193c-.652-.64-.972-1.469-.948-2.263a2.68 2.68 0 0 1 .066-.523 2.545 2.545 0 0 1 .619-1.164L9.13 8.114c1.058-1.134 3.204-1.27 4.43-.278l3.501 2.831c.593.48 1.461.387 1.94-.207a1.384 1.384 0 0 0-.207-1.943l-3.5-2.831c-.8-.647-1.766-1.045-2.774-1.202l2.015-2.158A1.384 1.384 0 0 0 13.483 0zm-2.866 12.815a1.38 1.38 0 0 0-1.38 1.382 1.38 1.38 0 0 0 1.38 1.382H20.79a1.38 1.38 0 0 0 1.38-1.382 1.38 1.38 0 0 0-1.38-1.382z",
        "instagram": "M12 0C8.74 0 8.333.015 7.053.072 5.775.132 4.905.333 4.14.63c-.789.306-1.459.717-2.126 1.384S.935 3.35.63 4.14C.333 4.905.131 5.775.072 7.053.012 8.333 0 8.74 0 12c0 3.259.014 3.668.072 4.948.058 1.277.26 2.148.558 2.913.306.788.717 1.459 1.384 2.126.667.666 1.336 1.079 2.126 1.384.766.296 1.636.499 2.913.558C8.333 23.988 8.74 24 12 24c3.259 0 3.668-.014 4.948-.072 1.277-.058 2.148-.262 2.913-.558.788-.306 1.459-.718 2.126-1.384.666-.667 1.079-1.335 1.384-2.126.296-.765.499-1.636.558-2.913.06-1.28.072-1.687.072-4.947 0-3.259-.014-3.667-.072-4.947-.06-1.277-.262-2.149-.558-2.913-.306-.789-.718-1.459-1.384-2.126C21.319 1.347 20.651.935 19.86.63c-.765-.297-1.636-.499-2.913-.558C15.667.012 15.26 0 12 0zm0 2.16c3.203 0 3.585.016 4.85.071 1.17.055 1.805.249 2.227.415.562.217.96.477 1.382.896.419.42.679.819.896 1.381.164.422.36 1.057.413 2.227.057 1.266.07 1.646.07 4.85s-.015 3.585-.074 4.85c-.061 1.17-.256 1.805-.421 2.227-.224.562-.479.96-.899 1.382-.419.419-.824.679-1.38.896-.42.164-1.065.36-2.235.413-1.274.057-1.649.07-4.859.07-3.211 0-3.586-.015-4.859-.074-1.171-.061-1.816-.256-2.236-.421-.569-.224-.96-.479-1.379-.899-.421-.419-.69-.824-.9-1.38-.165-.42-.359-1.065-.42-2.235-.045-1.26-.061-1.649-.061-4.844 0-3.196.016-3.586.061-4.861.061-1.17.255-1.814.42-2.234.21-.57.479-.96.9-1.381.419-.419.81-.689 1.379-.898.42-.166 1.051-.361 2.221-.421 1.275-.045 1.65-.06 4.859-.06l.045.03zm0 3.678c-3.405 0-6.162 2.76-6.162 6.162 0 3.405 2.76 6.162 6.162 6.162 3.405 0 6.162-2.76 6.162-6.162 0-3.405-2.76-6.162-6.162-6.162zM12 16c-2.21 0-4-1.79-4-4s1.79-4 4-4 4 1.79 4 4-1.79 4-4 4zm7.846-10.405c0 .795-.645 1.44-1.44 1.44-.795 0-1.44-.645-1.44-1.44 0-.794.645-1.439 1.44-1.439.795-.001 1.44.645 1.44 1.439z",
        "linkedin": "M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z",
        "gmail": "M24 5.457v13.909c0 .904-.732 1.636-1.636 1.636h-3.819V11.73L12 16.64l-6.545-4.91v9.273H1.636A1.636 1.636 0 0 1 0 19.366V5.457c0-2.023 2.309-3.178 3.927-1.964L5.455 4.64 12 9.548l6.545-4.91 1.528-1.145C21.69 2.28 24 3.434 24 5.457z",
        "tiktok": "M12.525.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07z",
        "firefox": "M23.555 8.444c-.09-.6-.204-1.197-.345-1.788-.106-.45-.293-.874-.559-1.263a3.84 3.84 0 0 0-.946-1.013c-.38-.264-.797-.469-1.244-.612a7.456 7.456 0 0 0-1.329-.218 7.956 7.956 0 0 0-1.291.014c-.404.044-.8.13-1.187.254-.383.122-.753.283-1.098.479a4.983 4.983 0 0 0-.958.73c-.277.278-.521.584-.724.918a5.047 5.047 0 0 0-.469 1.1 5.6 5.6 0 0 0-.162 1.244 5.95 5.95 0 0 0 .063 1.263 7.075 7.075 0 0 0 .316 1.244c.14.395.33.768.567 1.113.237.342.526.65.858.909.332.26.706.473 1.108.63.405.157.837.26 1.277.303.447.044.896.03 1.342-.043a6.87 6.87 0 0 0 1.279-.335c.4-.157.779-.362 1.127-.608.351-.25.666-.54.94-.865.272-.32.5-.677.68-1.055.179-.38.302-.78.364-1.188z",
    }
    return fallback

ICON_DATA = load_icons()

def get_icon_path(name: str) -> str:
    return ICON_DATA.get(name, ICON_DATA.get("github",""))

def embedded_font(filename: str, family: str, weight: int) -> str:
    encoded = base64.b64encode((FONT_DIR / filename).read_bytes()).decode("ascii")
    return (
        f"@font-face{{font-family:'{family}';font-style:normal;font-weight:{weight};"
        f"src:url(data:font/woff2;base64,{encoded}) format('woff2');}}"
    )

FONT_CSS = "\n".join((
    embedded_font("fragment-mono-latin-400-normal.woff2", "Fragment Mono", 400),
    embedded_font("bricolage-grotesque-latin-800-normal.woff2", "Bricolage Grotesque", 800),
    "text{font-family:'Fragment Mono',monospace}"
    ".display{font-family:'Bricolage Grotesque','Arial Black',sans-serif}"
))

# ── Color heat scale ───────────────────────────────────────────────────────
HEAT = ["#1C1E22","#2E4429","#4C7A38","#8FD694","#FFD45C","#FF8A3D"]

def heat_color(count: int) -> str:
    if count == 0: return HEAT[0]
    if count <= 2: return HEAT[1]
    if count <= 5: return HEAT[2]
    if count <= 9: return HEAT[3]
    if count <= 15: return HEAT[4]
    return HEAT[5]

# ── SVG helpers ─────────────────────────────────────────────────────────────
RM = """@media(prefers-reduced-motion:reduce){*,::before,::after{animation:none!important;transition:none!important}animate,animateMotion,animateTransform,set{display:none!important}}"""

def card_wrap(w: int, h: int, content: str, extra_defs: str = "") -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
  width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
  <defs>
    <style>
      {FONT_CSS}
      {RM}
    </style>
    {extra_defs}
  </defs>
  <rect width="{w}" height="{h}" rx="18" fill="{BG}" stroke="{BORDER}" stroke-width="1.5"/>
  {content}
</svg>"""

def esc(s: str) -> str:
    return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace('"',"&quot;")

def write_card(name: str, svg: str):
    path = CARDS / f"{name}.svg"
    path.write_text(svg, encoding="utf-8")
    print(f"  OK {name}.svg")

# ══════════════════════════════════════════════════════════════════════════════
# CARD 1 — HEADER
# ══════════════════════════════════════════════════════════════════════════════
def card_header(data: dict):
    W, H = 1280, 340
    followers = data.get("followers", 24)
    stars     = data.get("stars", 7)
    repos     = data.get("repos", 43)
    yearly    = data.get("yearly_contributions", 320)
    name      = data.get("name", FULL_NAME)
    sample_data = data.get("sample_data", False)

    # Avatar area (left side)
    ax, ay = 170, 170  # center of avatar circle

    anim = "" if STATIC else f"""
      <animateTransform attributeName="transform" type="rotate"
        values="0 {ax} {ay};360 {ax} {ay}" dur="20s" repeatCount="indefinite"/>"""

    # Orbiting tech logos
    orbit_icons = ["typescript","react","python","django","nodejs","docker","git","tailwindcss"]
    orbit_items = []
    for i, ic in enumerate(orbit_icons):
        angle = i * 45
        rad = math.radians(angle)
        ox = ax + 148 * math.cos(rad)
        oy = ay + 148 * math.sin(rad)
        path = get_icon_path(ic)
        anim_orb = "" if STATIC else f"""
          <animateTransform attributeName="transform" type="rotate"
            values="{angle} {ax} {ay};{angle+360} {ax} {ay}" dur="20s" repeatCount="indefinite"/>"""
        orbit_items.append(f"""
        <g transform="translate({ox-11},{oy-11})">
          <circle cx="11" cy="11" r="13" fill="{BG}" stroke="{BORDER}" stroke-width="1"/>
          <path d="{esc(path)}" fill="{TANG}" transform="scale(0.9166)"/>
          {anim_orb}
        </g>""")

    # Contribution halo bars (52 bars around avatar)
    calendar = data.get("calendar", [])
    weekly_counts = []
    for w in calendar[-52:]:
        total = sum(d.get("contributionCount",0) for d in w.get("contributionDays",[]))
        weekly_counts.append(total)
    while len(weekly_counts) < 52:
        weekly_counts.insert(0, 0)
    max_w = max(weekly_counts) if weekly_counts else 1

    halo_bars = []
    for i, cnt in enumerate(weekly_counts):
        angle = (i / 52) * 360 - 90
        rad = math.radians(angle)
        inner_r = 110
        bar_h = 5 + (cnt / max(max_w, 1)) * 25
        x1 = ax + inner_r * math.cos(rad)
        y1 = ay + inner_r * math.sin(rad)
        x2 = ax + (inner_r + bar_h) * math.cos(rad)
        y2 = ay + (inner_r + bar_h) * math.sin(rad)
        halo_bars.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{heat_color(cnt)}" stroke-width="2.5" stroke-linecap="round" opacity="0.85"/>'
        )

    # Avatar image
    avatar_url = f"https://avatars.githubusercontent.com/u/171261230?v=4"
    # We'll use the GitHub CDN avatar directly (works in GitHub markdown)
    avatar_href = f"https://avatars.githubusercontent.com/u/171261230?s=200&v=4"

    # Gradient ring
    ring_anim = "" if STATIC else f"""
      <animateTransform attributeName="gradientTransform" type="rotate"
        values="0 0.5 0.5;360 0.5 0.5" dur="4s" repeatCount="indefinite"/>"""

    # Status bubble
    status_x, status_y = ax + 68, ay + 68

    # Right side text
    rx = 350

    # Typewriter role animation
    role_anims = []
    total_dur = 22
    per_role = total_dur / len(ROLES)
    for i, role in enumerate(ROLES):
        begin = i * per_role
        role_anims.append(f"""
        <text id="role{i}" x="{rx}" y="145" font-family="monospace" font-size="18"
          fill="{TANG}" opacity="{'1' if STATIC and i == 0 else '0'}">
          {esc(role)}<tspan fill="{TANG}" opacity="1">▌</tspan>
          {"" if STATIC else f'''
          <animate attributeName="opacity" values="0;1;1;0"
            keyTimes="0;0.05;0.85;1"
            dur="{total_dur}s" begin="{begin:.1f}s" repeatCount="indefinite"/>'''}
        </text>""")

    stats = [
        (f"{followers}", "followers"),
        (f"{stars}★", "stars"),
        (f"{repos}", "repos"),
        (f"{yearly}", "this year"),
    ]
    stat_els = []
    for i, (val, label) in enumerate(stats):
        sx = rx + i * 185
        stat_els.append(f"""
        <text x="{sx}" y="252" font-family="monospace" font-size="26" font-weight="bold" fill="{TEXT}">{esc(val)}</text>
        <text x="{sx}" y="272" font-family="monospace" font-size="13" fill="{MUTED}">{esc(label)}</text>""")

    # Scan sweep animation
    sweep = "" if STATIC else f"""
      <rect x="{ax-100}" y="{ay-100}" width="200" height="200" rx="100"
        fill="url(#sweep_grad)" opacity="0.3" clip-path="url(#avatar_clip)">
        <animate attributeName="x" values="{ax-200};{ax+100}" dur="2s"
          begin="1s" repeatCount="indefinite"/>
      </rect>"""

    content = f"""
    <defs>
      <linearGradient id="ring_grad" x1="0" y1="0" x2="1" y2="1" gradientUnits="objectBoundingBox">
        <stop offset="0%" stop-color="{TANG}"/>
        <stop offset="50%" stop-color="{BUTTER}"/>
        <stop offset="100%" stop-color="{SAGE}"/>
        {ring_anim}
      </linearGradient>
      <linearGradient id="sweep_grad" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0%" stop-color="white" stop-opacity="0"/>
        <stop offset="50%" stop-color="white" stop-opacity="0.6"/>
        <stop offset="100%" stop-color="white" stop-opacity="0"/>
      </linearGradient>
      <clipPath id="avatar_clip">
        <circle cx="{ax}" cy="{ay}" r="96"/>
      </clipPath>
    </defs>

    <!-- Gradient ring -->
    <circle cx="{ax}" cy="{ay}" r="108" fill="none" stroke="url(#ring_grad)" stroke-width="4"/>

    <!-- Halo contribution bars -->
    {"".join(halo_bars)}

    <!-- Avatar image -->
    <image href="{esc(avatar_href)}" x="{ax-96}" y="{ay-96}"
      width="192" height="192" clip-path="url(#avatar_clip)"/>
    {sweep}
    {f'    <text x="{rx}" y="328" font-family="monospace" font-size="12" fill="{BUTTER}">SAMPLE DATA · set GITHUB_TOKEN for live metrics</text>' if sample_data else ''}

    <!-- Status bubble -->
    <circle cx="{status_x}" cy="{status_y}" r="10" fill="{BG}" stroke="{BORDER}" stroke-width="1.5"/>
    <circle cx="{status_x}" cy="{status_y}" r="6" fill="{SAGE}">
      {"" if STATIC else '<animate attributeName="r" values="4;6;4" dur="2s" repeatCount="indefinite"/>'}
    </circle>

    <!-- Orbiting logos -->
    {"".join(orbit_items)}

    <!-- Right side: terminal header -->
    <text x="{rx}" y="70" font-family="monospace" font-size="13" fill="{MUTED}">~/github $ whoami</text>
    <text class="display" x="{rx}" y="110" font-family="'Arial Black',sans-serif" font-size="52" font-weight="800" fill="{TEXT}">{esc(name)}</text>

    <!-- Role typewriter -->
    {"".join(role_anims)}

    <!-- Info lines -->
    <text x="{rx}" y="170" font-family="monospace" font-size="14" fill="{MUTED}">📍 {esc(LOCATION)}</text>
    <text x="{rx}" y="190" font-family="monospace" font-size="14" fill="{MUTED}">🎓 {esc(COLLEGE)}</text>
    <text x="{rx}" y="210" font-family="monospace" font-size="14" fill="{MUTED}">🌱 {esc(LEARNING)}</text>

    <!-- Stats row -->
    {"".join(stat_els)}

    <!-- Profile views badge -->
    <image href="https://komarev.com/ghpvc/?username={USERNAME}&amp;color=FF8A3D&amp;style=flat-square&amp;label=profile+views"
      x="{rx}" y="289" height="22"/>
    """

    write_card("01-header", card_wrap(W, H, content))

# ══════════════════════════════════════════════════════════════════════════════
# CARD 2 — ABOUT CHAT
# ══════════════════════════════════════════════════════════════════════════════
def card_about():
    W, H = 1280, 420
    bubbles = [
        ("q", "Who are you?"),
        ("a", f"Hey! I'm {FULL_NAME} — a full-stack developer from Dar es Salaam 🇹🇿"),
        ("q", "What do you build?"),
        ("a", "Web apps, REST APIs, management systems — anything that solves real problems."),
        ("q", "Favourite stack?"),
        ("a", "Django + React + TypeScript, with PostgreSQL on the backend 🔥"),
        ("q", "What are you learning?"),
        ("a", f"{LEARNING} — always levelling up 🚀"),
    ]

    items = []
    base_y = 85
    total_dur = 22
    per_bubble = total_dur / len(bubbles)

    for i, (kind, text) in enumerate(bubbles):
        y = base_y + i * 42
        is_q = kind == "q"
        fill = "#2C2F34" if is_q else TANG
        tx = 180 if is_q else 1100
        anchor = "start" if is_q else "end"
        bx = 170 if is_q else 680
        bw = min(len(text) * 8.5 + 30, 650)
        if not is_q:
            bx = 1110 - bw

        # Appear animation
        begin = i * per_bubble
        appear = "" if STATIC else f"""
          <animate attributeName="opacity" values="0;0;1" keyTimes="0;{begin/total_dur:.3f};{min((begin+1)/total_dur,1):.3f}"
            dur="{total_dur}s" repeatCount="indefinite"/>"""

        items.append(f"""
        <g opacity="{'1' if STATIC else '0'}">
          {appear}
          <rect x="{bx}" y="{y-22}" width="{bw:.0f}" height="32" rx="12" fill="{fill}" opacity="0.9"/>
          <text x="{tx if is_q else bx + bw/2}" y="{y}" font-family="monospace" font-size="14"
            fill="{TEXT}" text-anchor="{'start' if is_q else 'middle'}">{esc(text)}</text>
        </g>""")

    # Mini avatar + header
    header = f"""
    <image href="https://avatars.githubusercontent.com/u/171261230?s=40&amp;v=4"
      x="30" y="20" width="40" height="40" clip-path="url(#mini_clip)"/>
    <clipPath id="mini_clip"><circle cx="50" cy="40" r="20"/></clipPath>
    <circle cx="62" cy="52" r="6" fill="{SAGE}"/>
    <text x="82" y="37" font-family="monospace" font-size="14" font-weight="bold" fill="{TEXT}">{esc(FULL_NAME)}</text>
    <text x="82" y="54" font-family="monospace" font-size="12" fill="{SAGE}">online · usually replies in a commit</text>
    <line x1="30" y1="70" x2="1250" y2="70" stroke="{BORDER}" stroke-width="1"/>
    """

    write_card("02-about", card_wrap(W, H, header + "\n".join(items)))

# ══════════════════════════════════════════════════════════════════════════════
# CARD 3 — TECH STACK (3 rings)
# ══════════════════════════════════════════════════════════════════════════════
def card_tech_stack():
    W, H = 1280, 380
    rings = [
        {"title":"Languages",    "color":TANG,   "items":["python","typescript","php","javascript","html5","css3","sql"][:6],
         "cx":220, "cy":200, "rx":160, "ry":55, "tilt":-12},
        {"title":"Frameworks",   "color":BUTTER, "items":["react","django","nodejs","nextjs","fastapi","tailwindcss"][:6],
         "cx":640, "cy":190, "rx":160, "ry":55, "tilt":0},
        {"title":"Tools & Cloud","color":SAGE,   "items":["docker","git","postgresql","redis","linux","vercel"][:6],
         "cx":1060,"cy":200, "rx":160, "ry":55, "tilt":12},
    ]

    all_items = []
    for ring in rings:
        cx, cy, rx_, ry_, n = ring["cx"], ring["cy"], ring["rx"], ring["ry"], len(ring["items"])
        col = ring["color"]

        all_items.append(
            f'<text x="{cx}" y="{cy-ry_-20}" font-family="monospace" font-size="13" '
            f'fill="{col}" text-anchor="middle" font-weight="bold">{esc(ring["title"])}</text>'
        )
        # Draw ellipse ring
        all_items.append(
            f'<ellipse cx="{cx}" cy="{cy}" rx="{rx_}" ry="{ry_}" '
            f'fill="none" stroke="{col}" stroke-width="1" stroke-dasharray="6 4" opacity="0.4"/>'
        )

        dur = 12 if ring["tilt"] == 0 else 14
        for j, ic in enumerate(ring["items"]):
            angle_deg = j * (360 / n)
            path = get_icon_path(ic)
            # Ball position on ellipse
            angle_rad = math.radians(angle_deg)
            bx = cx + rx_ * math.cos(angle_rad)
            by = cy + ry_ * math.sin(angle_rad)

            front = math.cos(angle_rad) >= 0  # simplified front/back
            opacity = "1" if front else "0.4"
            scale = "1" if front else "0.75"

            anim_move = "" if STATIC else f"""
              <animateTransform attributeName="transform" type="rotate"
                values="{angle_deg} {cx} {cy};{angle_deg+360} {cx} {cy}"
                dur="{dur}s" repeatCount="indefinite"/>"""

            all_items.append(f"""
            <g transform="translate({bx-14},{by-14})" opacity="{opacity}">
              <circle cx="14" cy="14" r="16" fill="url(#ball_grad)" filter="url(#ball_shadow)"/>
              <path d="{esc(path)}" fill="{col}" transform="scale(1.17) translate(0,0)" opacity="0.9"/>
              {anim_move}
            </g>""")

    defs = f"""
    <radialGradient id="ball_grad" cx="35%" cy="30%">
      <stop offset="0%" stop-color="#E8E0D5"/>
      <stop offset="60%" stop-color="#C5BDB4"/>
      <stop offset="100%" stop-color="#8C8580"/>
    </radialGradient>
    <filter id="ball_shadow" x="-30%" y="-30%" width="160%" height="160%">
      <feDropShadow dx="1" dy="2" stdDeviation="2" flood-color="#000" flood-opacity="0.5"/>
    </filter>"""

    write_card("03-tech-stack", card_wrap(W, H, "\n".join(all_items), defs))

# ══════════════════════════════════════════════════════════════════════════════
# CARD 4a — GITHUB STATS (half card)
# ══════════════════════════════════════════════════════════════════════════════
def card_stats(data: dict):
    W, H = 630, 320
    commits = data.get("commits", 480)
    prs = data.get("prs", 18)
    issues = data.get("issues", 12)
    stars = data.get("stars", 7)
    repos = data.get("repos", 43)
    contrib = data.get("contributed_to", 8)

    bars_data = [
        ("Commits", commits, TANG),
        ("PRs",     prs,     BUTTER),
        ("Issues",  issues,  SAGE),
        ("Stars",   stars,   BLUSH),
        ("Repos",   repos,   TANG),
        ("Contrib", contrib, BUTTER),
    ]
    max_v = max(v for _, v, _ in bars_data)

    BAR_H = 36
    items = []
    for i, (label, val, col) in enumerate(bars_data):
        bx = 30
        by = 50 + i * (BAR_H + 10)
        bar_w = max(4, int((val / max(max_v, 1)) * 350))

        grow = "" if STATIC else f"""
          <animate attributeName="width" values="0;{bar_w}" dur="1.5s"
            begin="{i*0.2}s" fill="freeze"/>"""

        items.append(f"""
        <text x="{bx}" y="{by+22}" font-family="monospace" font-size="13" fill="{MUTED}">{esc(label)}</text>
        <rect x="{bx+65}" y="{by+8}" width="{bar_w if STATIC else 0}" height="{BAR_H-16}" rx="4" fill="{col}">
          {grow}
        </rect>
        <text x="{bx+65+bar_w+8}" y="{by+22}" font-family="monospace" font-size="13" fill="{TEXT}">{val}</text>""")

    # Rank coin
    score = commits + prs * 20 + issues * 5 + stars * 25 + repos * 10
    rank = next(
        (grade for minimum, grade in (
            (10000, "S"), (5000, "A+"), (2500, "A"),
            (1200, "A-"), (500, "B+"), (0, "B"),
        ) if score >= minimum),
        "B",
    )
    coin_x, coin_y = 530, 160
    flip = "" if STATIC else f"""
      <animateTransform attributeName="transform" type="scale"
        values="1 1;0.1 1;1 1" dur="6s" repeatCount="indefinite"
        additive="sum"/>"""

    coin = f"""
    <g transform="translate({coin_x},{coin_y})">
      <circle r="55" fill="url(#coin_grad)" stroke="{BUTTER}" stroke-width="3"/>
      <circle r="45" fill="none" stroke="{BUTTER}" stroke-width="1" opacity="0.4"/>
      <text x="0" y="10" font-family="monospace" font-size="30" font-weight="bold"
        fill="{BG}" text-anchor="middle">{rank}</text>
      <text x="0" y="30" font-family="monospace" font-size="11"
        fill="{BG}" text-anchor="middle" opacity="0.7">RANK</text>
      {flip}
    </g>"""

    title = f'<text x="315" y="30" font-family="monospace" font-size="16" font-weight="bold" fill="{TEXT}" text-anchor="middle">GitHub Stats</text>'

    defs = f"""
    <linearGradient id="coin_grad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{BUTTER}"/>
      <stop offset="100%" stop-color="#C8900A"/>
    </linearGradient>"""

    write_card("04a-stats", card_wrap(W, H, title + "\n".join(items) + coin, defs))

# ══════════════════════════════════════════════════════════════════════════════
# CARD 4b — LANGUAGES (half card)
# ══════════════════════════════════════════════════════════════════════════════
def card_languages(data: dict):
    W, H = 630, 320
    langs = data.get("languages", {})
    if not langs:
        content = f"""
        <text x="315" y="30" font-family="monospace" font-size="16" font-weight="bold"
          fill="{TEXT}" text-anchor="middle">Most Used Languages</text>
        <text x="315" y="170" font-family="monospace" font-size="14"
          fill="{MUTED}" text-anchor="middle">Language data unavailable</text>"""
        write_card("04b-languages", card_wrap(W, H, content))
        return

    # Normalize to top 6
    total = sum(langs.values())
    if total <= 0:
        write_card("04b-languages", card_wrap(W, H, '<text x="315" y="170" text-anchor="middle">Language data unavailable</text>'))
        return
    top6 = sorted(langs.items(), key=lambda x: x[1], reverse=True)[:6]
    colors = [TANG, BUTTER, SAGE, BLUSH, "#A29C94", "#6B8FA3"]

    # Donut chart
    cx, cy, r_outer, r_inner = 220, 165, 120, 68
    segments = []
    angle = -90.0
    for i, (lang, count) in enumerate(top6):
        pct = count / total
        sweep = pct * 360
        a1 = math.radians(angle)
        a2 = math.radians(angle + sweep)
        x1 = cx + r_outer * math.cos(a1)
        y1 = cy + r_outer * math.sin(a1)
        x2 = cx + r_outer * math.cos(a2)
        y2 = cy + r_outer * math.sin(a2)
        ix1 = cx + r_inner * math.cos(a2)
        iy1 = cy + r_inner * math.sin(a2)
        ix2 = cx + r_inner * math.cos(a1)
        iy2 = cy + r_inner * math.sin(a1)
        large = 1 if sweep > 180 else 0
        d = (f"M {x1:.2f} {y1:.2f} A {r_outer} {r_outer} 0 {large} 1 {x2:.2f} {y2:.2f} "
             f"L {ix1:.2f} {iy1:.2f} A {r_inner} {r_inner} 0 {large} 0 {ix2:.2f} {iy2:.2f} Z")

        anim_appear = "" if STATIC else f"""
          <animate attributeName="opacity" values="0;1" dur="0.5s" begin="{i*0.3}s" fill="freeze"/>"""
        segments.append(f'<path d="{esc(d)}" fill="{colors[i]}" opacity="{1 if STATIC else 0}">{anim_appear}</path>')
        angle += sweep

    # Legend
    legend = []
    for i, (lang, count) in enumerate(top6):
        pct = round(count / total * 100)
        lx, ly = 390, 80 + i * 38
        legend.append(f"""
        <rect x="{lx}" y="{ly-14}" width="14" height="14" rx="3" fill="{colors[i]}"/>
        <text x="{lx+22}" y="{ly}" font-family="monospace" font-size="14" fill="{TEXT}">{esc(lang)}</text>
        <text x="{lx+200}" y="{ly}" font-family="monospace" font-size="13" fill="{MUTED}" text-anchor="end">{pct}%</text>""")

    # Center label
    top_lang = top6[0][0] if top6 else "TypeScript"
    center = f"""
    <text x="{cx}" y="{cy-8}" font-family="monospace" font-size="13" fill="{MUTED}" text-anchor="middle">top lang</text>
    <text x="{cx}" y="{cy+14}" font-family="monospace" font-size="16" font-weight="bold" fill="{TEXT}" text-anchor="middle">{esc(top_lang)}</text>"""

    title = f'<text x="315" y="30" font-family="monospace" font-size="16" font-weight="bold" fill="{TEXT}" text-anchor="middle">Most Used Languages</text>'

    write_card("04b-languages", card_wrap(W, H, title + "\n".join(segments) + center + "\n".join(legend)))

# ══════════════════════════════════════════════════════════════════════════════
# CARD 5 — STREAK
# ══════════════════════════════════════════════════════════════════════════════
def card_streak(data: dict):
    W, H = 1280, 220
    calendar = data.get("calendar", [])
    total_contrib = data.get("yearly_contributions", 0)

    # Calculate streak from calendar
    all_days = []
    for w in calendar:
        for d in w.get("contributionDays", []):
            all_days.append(d)
    all_days.sort(key=lambda d: d.get("date",""))

    import datetime
    today = datetime.date.today()
    current_days = [
        day for day in all_days
        if day.get("date") and datetime.date.fromisoformat(day["date"]) <= today
    ]
    if current_days and current_days[-1].get("date") == str(today) and current_days[-1].get("contributionCount", 0) == 0:
        current_days.pop()

    current_streak = 0
    longest_streak = 0
    cur = 0
    streak_start = ""
    longest_start = ""
    longest_end = ""
    start = ""

    for d in reversed(current_days):
        if d.get("contributionCount", 0) > 0:
            cur += 1
            if cur == 1:
                streak_start = d.get("date","")
        else:
            current_streak = cur
            break
    current_streak = max(current_streak, cur)

    cur = 0
    start = ""
    for d in all_days:
        if d.get("contributionCount", 0) > 0:
            cur += 1
            if cur == 1:
                start = d.get("date","")
            if cur > longest_streak:
                longest_streak = cur
                longest_start = start
                longest_end = d.get("date","")
        else:
            cur = 0

    if not longest_start:
        longest_start = "—"
        longest_end = "—"
    if not streak_start:
        streak_start = "—"

    # Flame animation
    flame_anim = "" if STATIC else """
      <animate attributeName="d"
        values="M20 35 Q15 20 20 10 Q22 5 25 10 Q30 20 25 35 Z;
                M20 35 Q12 18 22 8 Q25 3 28 9 Q33 20 25 35 Z;
                M20 35 Q15 20 20 10 Q22 5 25 10 Q30 20 25 35 Z"
        dur="1.2s" repeatCount="indefinite"/>"""

    items = [
        {"label":"Total Contributions", "val":str(total_contrib), "sub":"This year", "col":SAGE, "x":213},
        {"label":"Current Streak",      "val":f"{current_streak} {'day' if current_streak == 1 else 'days'}", "sub":f"Since {streak_start}", "col":TANG, "x":640, "flame":True},
        {"label":"Longest Streak",      "val":f"{longest_streak} {'day' if longest_streak == 1 else 'days'}", "sub":f"{longest_start} → {longest_end}", "col":BUTTER, "x":1067},
    ]

    els = []
    for it in items:
        x = it["x"]
        col = it["col"]
        flame = ""
        if it.get("flame") and not STATIC:
            flame = f"""
            <g transform="translate({x-15},55)">
              <path d="M20 35 Q15 20 20 10 Q22 5 25 10 Q30 20 25 35 Z" fill="{TANG}" opacity="0.9">
                {flame_anim}
              </path>
            </g>"""

        # Progress ring for current streak
        ring = ""
        if it.get("flame"):
            prog = min(current_streak / 30, 1.0)
            circ = 2 * math.pi * 50
            dash = prog * circ
            ring = f"""
            <circle cx="{x}" cy="130" r="50" fill="none" stroke="{BORDER}" stroke-width="6"/>
            <circle cx="{x}" cy="130" r="50" fill="none" stroke="{col}" stroke-width="6"
              stroke-dasharray="{dash:.1f} {circ:.1f}" stroke-dashoffset="{circ/4:.1f}"
              stroke-linecap="round"/>"""

        els.append(f"""
        {ring}{flame}
        <text x="{x}" y="{'140' if it.get('flame') else '110'}" font-family="monospace" font-size="{'24' if it.get('flame') else '32'}"
          font-weight="bold" fill="{col}" text-anchor="middle">{esc(it['val'])}</text>
        <text x="{x}" y="175" font-family="monospace" font-size="14" fill="{TEXT}" text-anchor="middle">{esc(it['label'])}</text>
        <text x="{x}" y="195" font-family="monospace" font-size="12" fill="{MUTED}" text-anchor="middle">{esc(it['sub'])}</text>""")

    dividers = f"""
    <line x1="427" y1="50" x2="427" y2="200" stroke="{BORDER}" stroke-width="1" opacity="0.5"/>
    <line x1="853" y1="50" x2="853" y2="200" stroke="{BORDER}" stroke-width="1" opacity="0.5"/>
    <text x="640" y="35" font-family="monospace" font-size="16" font-weight="bold" fill="{TEXT}" text-anchor="middle">Contribution Streak</text>"""

    write_card("05-streak", card_wrap(W, H, dividers + "\n".join(els)))

# ══════════════════════════════════════════════════════════════════════════════
# CARD 6 — CONTRIBUTION GRID (Tetris)
# ══════════════════════════════════════════════════════════════════════════════
def card_tetris(data: dict):
    W, H = 1280, 300
    calendar = data.get("calendar", sample_calendar())
    if not calendar:
        calendar = sample_calendar()

    CELL = 16
    GAP = 3
    COLS = min(len(calendar), 53)
    ROWS = 7
    gw = COLS * (CELL + GAP)
    gh = ROWS * (CELL + GAP)
    ox = (W - gw) // 2
    oy = 60

    cells = []
    max_count = 0
    for w in calendar:
        for d in w.get("contributionDays",[]):
            max_count = max(max_count, d.get("contributionCount",0))

    busiest_day = None
    busiest_count = 0
    for wi, w in enumerate(calendar):
        for d in w.get("contributionDays",[]):
            cnt = d.get("contributionCount",0)
            if cnt > busiest_count:
                busiest_count = cnt
                busiest_day = (wi, d.get("weekday",0), cnt, d.get("date",""))

    for wi, w in enumerate(calendar[:COLS]):
        for d in w.get("contributionDays",[]):
            di = d.get("weekday", 0)
            cnt = d.get("contributionCount",0)
            cx = ox + wi * (CELL + GAP)
            cy = oy + di * (CELL + GAP)
            col = heat_color(cnt)
            today_pulse = ""
            import datetime
            today_str = str(datetime.date.today())
            if d.get("date","") == today_str and not STATIC:
                today_pulse = f'<animate attributeName="opacity" values="1;0.4;1" dur="2s" repeatCount="indefinite"/>'

            # Tetris drop animation
            drop_anim = "" if STATIC else f"""
              <animateTransform attributeName="transform" type="translate"
                values="0,-{cy+CELL};0,0;0,4;0,0;0,0;0,{H};0,-{cy+CELL}"
                keyTimes="0;0.04;0.055;0.07;0.72;0.82;1"
                dur="16s" begin="{wi * 0.08:.2f}s" repeatCount="indefinite"/>"""

            cells.append(f"""
            <rect x="{cx}" y="{cy}" width="{CELL}" height="{CELL}" rx="2" fill="{col}">
              {today_pulse}
              {drop_anim}
            </rect>""")

    # Month labels
    months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    month_labels = []
    cur_month = -1
    import datetime
    for wi, w in enumerate(calendar[:COLS]):
        days = w.get("contributionDays",[])
        if days:
            d_str = days[0].get("date","2024-01-01")
            try:
                month = int(d_str.split("-")[1]) - 1
                if month != cur_month:
                    cur_month = month
                    mx = ox + wi * (CELL + GAP)
                    month_labels.append(
                        f'<text x="{mx}" y="{oy-10}" font-family="monospace" font-size="11" fill="{MUTED}">{months[month]}</text>'
                    )
            except Exception:
                pass

    # Weekday labels
    day_labels = ["Mon","","Wed","","Fri","","Sun"]
    week_labels = []
    for di, dl in enumerate(day_labels):
        if dl:
            week_labels.append(
                f'<text x="{ox-32}" y="{oy + di*(CELL+GAP) + CELL}" font-family="monospace" font-size="10" fill="{MUTED}">{dl}</text>'
            )

    # Legend
    legend_x = W - 200
    legend_y = H - 32
    legend_items = ["Less"] + [""] * 4 + ["More"]
    legend = [f'<text x="{legend_x-40}" y="{legend_y+10}" font-family="monospace" font-size="11" fill="{MUTED}">Less</text>']
    for li, hc in enumerate(HEAT):
        legend.append(f'<rect x="{legend_x + li*22}" y="{legend_y}" width="16" height="16" rx="2" fill="{hc}"/>')
    legend.append(f'<text x="{legend_x + 6*22 + 4}" y="{legend_y+10}" font-family="monospace" font-size="11" fill="{MUTED}">More</text>')

    # Tooltip for busiest day
    tooltip = ""
    if busiest_day:
        bwi, bdi, bcnt, bdate = busiest_day
        bx = ox + bwi * (CELL + GAP)
        by = oy + bdi * (CELL + GAP)
        tooltip = f"""
        <rect x="{bx-5}" y="{by-30}" width="130" height="22" rx="4" fill="{BUTTER}" opacity="0.95"/>
        <text x="{bx+60}" y="{by-15}" font-family="monospace" font-size="11" fill="{BG}" text-anchor="middle">{bcnt} contributions · {esc(bdate)}</text>
        <line x1="{bx+8}" y1="{by-8}" x2="{bx+8}" y2="{by}" stroke="{BUTTER}" stroke-width="1.5"/>"""

    # Crane (gantry)
    crane_anim = "" if STATIC else f"""
      <animateTransform attributeName="transform" type="translate"
        values="0,0;{gw},0;0,0" dur="16s" repeatCount="indefinite"/>"""

    crane = f"""
    <line x1="{ox}" y1="28" x2="{ox+gw}" y2="28" stroke="{BORDER}" stroke-width="4"/>
    <g transform="translate({ox-10},0)">
      {crane_anim}
      <rect x="0" y="30" width="{CELL+8}" height="8" rx="2" fill="{BUTTER}"/>
      <line x1="{CELL//2+4}" y1="38" x2="{CELL//2+4}" y2="{oy-5}" stroke="{MUTED}" stroke-width="2"/>
      <rect x="-2" y="{oy-14}" width="{CELL+12}" height="10" rx="3" fill="{TANG}"/>
    </g>"""

    import datetime
    title = f'<text x="640" y="20" font-family="monospace" font-size="16" font-weight="bold" fill="{TEXT}" text-anchor="middle">Contribution Tetris — {datetime.date.today().year}</text>'
    sweep = "" if STATIC else f"""
    <rect x="{ox-gw}" y="{oy}" width="{gw}" height="{gh}" fill="url(#grid_sweep)" opacity="0.15">
      <animate attributeName="x" values="{ox-gw};{ox+gw}" dur="16s" repeatCount="indefinite"/>
    </rect>"""
    defs = f"""
    <linearGradient id="grid_sweep" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="white" stop-opacity="0"/>
      <stop offset="0.5" stop-color="white" stop-opacity="0.7"/>
      <stop offset="1" stop-color="white" stop-opacity="0"/>
    </linearGradient>"""
    content = title + "\n".join(month_labels + week_labels + cells) + sweep + tooltip + crane + "\n".join(legend)
    write_card("06-tetris", card_wrap(W, H, content, defs))

# ══════════════════════════════════════════════════════════════════════════════
# CARD 7 — 3D ACTIVITY RIBBON
# ══════════════════════════════════════════════════════════════════════════════
def card_activity(data: dict):
    W, H = 1280, 260
    calendar = data.get("calendar", sample_calendar())

    # Last 60 days
    all_days = []
    for w in calendar:
        for d in w.get("contributionDays",[]):
            all_days.append(d)
    all_days.sort(key=lambda d: d.get("date",""))
    days60 = all_days[-60:] if len(all_days) >= 60 else all_days

    if not days60:
        content = f"""
        <text x="640" y="30" font-family="monospace" font-size="16" font-weight="bold"
          fill="{TEXT}" text-anchor="middle">Contribution Activity · Last 60 Days</text>
        <text x="640" y="150" font-family="monospace" font-size="14"
          fill="{MUTED}" text-anchor="middle">Contribution activity unavailable</text>"""
        write_card("07-activity", card_wrap(W, H, content))
        return

    max_c = max(d.get("contributionCount",0) for d in days60) or 1

    # Isometric ribbon
    ox = 50
    oy = 200
    dx = (W - 100) / max(len(days60), 1)
    base_h = 20
    max_rise = 100

    roof_pts = []
    for i, d in enumerate(days60):
        cnt = d.get("contributionCount", 0)
        h = base_h + (cnt / max_c) * max_rise
        x = ox + i * dx
        roof_pts.append((x, oy - h))

    # Build ribbon polygon (top face)
    top_pts = " ".join(f"{x:.1f},{y:.1f}" for x,y in roof_pts)
    bot_pts = " ".join(f"{ox + i*dx:.1f},{oy:.1f}" for i in range(len(days60)))
    # Front face (gradient)
    for i in range(len(days60)-1):
        x1,y1 = roof_pts[i]
        x2,y2 = roof_pts[i+1]
        x3 = ox + (i+1) * dx
        x4 = ox + i * dx
        col = TANG if days60[i].get("contributionCount",0) > max_c/2 else BUTTER
        # draw vertical quads

    # Simple 2.5D ribbon as area path
    pts_top = " ".join(f"{x:.1f},{y:.1f}" for x,y in roof_pts)
    pts_bot = " ".join(f"{ox + i*dx:.1f},{oy:.1f}" for i in range(len(days60)))
    pts_all = pts_top + " " + " ".join(f"{ox + i*dx:.1f},{oy:.1f}" for i in range(len(days60)-1,-1,-1))

    # Find peak
    peak_i = max(range(len(days60)), key=lambda i: days60[i].get("contributionCount",0))
    peak_x = ox + peak_i * dx
    peak_y = roof_pts[peak_i][1]
    peak_cnt = days60[peak_i].get("contributionCount",0)

    # Dot riding the ridge
    dot_path = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x,y in roof_pts)
    dot_anim = "" if STATIC else f"""
      <circle r="6" fill="{TANG}" stroke="white" stroke-width="2">
        <animateMotion dur="6s" repeatCount="indefinite">
          <mpath xlink:href="#ribbon_path"/>
        </animateMotion>
      </circle>"""

    # Floor grid (isometric)
    floor_lines = []
    for i in range(0, len(days60), 5):
        x = ox + i * dx
        floor_lines.append(f'<line x1="{x:.1f}" y1="{oy}" x2="{x:.1f}" y2="{oy+20}" stroke="{BORDER}" stroke-width="0.5"/>')

    # Build ribbon with gradient fills
    ribbon_quads = []
    for i in range(len(days60)-1):
        x1,y1 = roof_pts[i]
        x2,y2 = roof_pts[i+1]
        bx1 = ox + i * dx
        bx2 = ox + (i+1) * dx
        cnt = days60[i].get("contributionCount",0)
        t = cnt / max_c
        # Interpolate color TANG to BUTTER
        col = TANG if t > 0.5 else BUTTER
        ribbon_quads.append(
            f'<polygon points="{x1:.1f},{y1:.1f} {x2:.1f},{y2:.1f} {bx2:.1f},{oy} {bx1:.1f},{oy}" fill="{col}" opacity="{0.5 + 0.5*t:.2f}"/>'
        )

    peak_tag = f"""
    <rect x="{peak_x-50:.1f}" y="{peak_y-32:.1f}" width="100" height="24" rx="6" fill="{TANG}" opacity="0.95"/>
    <text x="{peak_x:.1f}" y="{peak_y-16:.1f}" font-family="monospace" font-size="12" fill="{BG}" text-anchor="middle">peak: {peak_cnt}</text>
    <line x1="{peak_x:.1f}" y1="{peak_y:.1f}" x2="{peak_x:.1f}" y2="{peak_y-8:.1f}" stroke="{TANG}" stroke-width="1.5"/>"""

    title = f'<text x="640" y="30" font-family="monospace" font-size="16" font-weight="bold" fill="{TEXT}" text-anchor="middle">Contribution Activity · Last 60 Days</text>'

    content = f"""
    {title}
    <defs>
      <path id="ribbon_path" d="{dot_path}"/>
    </defs>
    {"".join(floor_lines)}
    {"".join(ribbon_quads)}
    <!-- top line -->
    <polyline points="{pts_top}" fill="none" stroke="{BUTTER}" stroke-width="2.5"/>
    <!-- floor shadow -->
    <line x1="{ox}" y1="{oy}" x2="{ox+len(days60)*dx:.1f}" y2="{oy}" stroke="{BORDER}" stroke-width="2"/>
    {peak_tag}
    {dot_anim}
    <!-- x-axis labels -->
    <text x="{ox}" y="{oy+40}" font-family="monospace" font-size="11" fill="{MUTED}">60 days ago</text>
    <text x="{ox+len(days60)*dx:.1f}" y="{oy+40}" font-family="monospace" font-size="11" fill="{MUTED}" text-anchor="end">today</text>
    """
    write_card("07-activity", card_wrap(W, H, content))

# ══════════════════════════════════════════════════════════════════════════════
# CARD 8 — TROPHY CABINET
# ══════════════════════════════════════════════════════════════════════════════
def card_trophies(data: dict):
    W, H = 1280, 290
    commits = data.get("commits", 480)
    stars   = data.get("stars", 7)
    prs     = data.get("prs", 18)
    repos   = data.get("repos", 43)
    followers = data.get("followers", 24)
    issues  = data.get("issues", 12)
    years   = data.get("account_years", 2)

    trophies = [
        {"label":"Commits",   "val":commits,   "thresholds":[500,250,100], "max":500},
        {"label":"Stars",     "val":stars,     "thresholds":[50,20,5],    "max":50},
        {"label":"PRs",       "val":prs,       "thresholds":[100,50,10],  "max":100},
        {"label":"Repos",     "val":repos,     "thresholds":[50,20,10],   "max":50},
        {"label":"Followers", "val":followers, "thresholds":[100,50,10],  "max":100},
        {"label":"Issues",    "val":issues,    "thresholds":[100,50,10],  "max":100},
        {"label":"Years",     "val":years,     "thresholds":[5,3,1],      "max":5},
    ]

    def rank_color(val, thresholds):
        if val >= thresholds[0]: return BUTTER  # gold
        if val >= thresholds[1]: return "#C0C0C0"  # silver
        if val >= thresholds[2]: return "#CD7F32"  # bronze
        return MUTED

    items = []
    for i, t in enumerate(trophies):
        x = 80 + i * 174
        col = rank_color(t["val"], t["thresholds"])
        progress = min(t["val"] / max(t["thresholds"][0], 1), 1.0)
        bar_w = int(progress * 110)

        # Trophy cup shape (simplified SVG path)
        # Cylindrical gradient turntable animation
        spin = "" if STATIC else f"""
          <animateTransform attributeName="transform" type="rotate"
            values="0 {x} 160;360 {x} 160" dur="8s" begin="{i*0.5}s" repeatCount="indefinite"/>"""

        items.append(f"""
        <!-- Trophy {i+1}: {t['label']} -->
        <g transform="translate(0,0)">
          <!-- Cup body -->
          <ellipse cx="{x}" cy="130" rx="38" ry="12" fill="{col}" opacity="0.3"/>
          <rect x="{x-30}" y="90" width="60" height="45" rx="8" fill="url(#trophy_grad_{i})"/>
          <ellipse cx="{x}" cy="90" rx="30" ry="8" fill="{col}" opacity="0.8"/>
          <!-- Handles -->
          <path d="M{x-30},100 Q{x-50},110 {x-30},120" fill="none" stroke="{col}" stroke-width="4" stroke-linecap="round"/>
          <path d="M{x+30},100 Q{x+50},110 {x+30},120" fill="none" stroke="{col}" stroke-width="4" stroke-linecap="round"/>
          <!-- Stem -->
          <rect x="{x-6}" y="135" width="12" height="25" fill="{col}" opacity="0.7"/>
          <!-- Base -->
          <rect x="{x-28}" y="158" width="56" height="10" rx="4" fill="{col}" opacity="0.8"/>
          <!-- Rank text -->
          <text x="{x}" y="118" font-family="monospace" font-size="18" font-weight="bold" fill="{BG}" text-anchor="middle">{esc(str(t['val']))}</text>
          <!-- Label -->
          <text x="{x}" y="195" font-family="monospace" font-size="12" fill="{TEXT}" text-anchor="middle">{esc(t['label'])}</text>
          <!-- Progress bar -->
          <rect x="{x-55}" y="205" width="110" height="6" rx="3" fill="{BORDER}"/>
          <rect x="{x-55}" y="205" width="{bar_w}" height="6" rx="3" fill="{col}"/>
          <!-- Spotlight -->
          <ellipse cx="{x}" cy="250" rx="40" ry="8" fill="{col}" opacity="0.07"/>
          <defs>
            <linearGradient id="trophy_grad_{i}" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stop-color="{col}" stop-opacity="0.6"/>
              <stop offset="40%" stop-color="{col}" stop-opacity="1"/>
              <stop offset="100%" stop-color="{col}" stop-opacity="0.5"/>
              {'' if STATIC else f'<animateTransform attributeName="gradientTransform" type="translate" values="-1,0;1,0;-1,0" dur="3s" begin="{i*0.4}s" repeatCount="indefinite"/>'}
            </linearGradient>
          </defs>
        </g>""")

    title = f'<text x="640" y="40" font-family="monospace" font-size="16" font-weight="bold" fill="{TEXT}" text-anchor="middle">🏆 Trophy Cabinet</text>'
    write_card("08-trophies", card_wrap(W, H, title + "\n".join(items)))

# ══════════════════════════════════════════════════════════════════════════════
# CARD 9 — ACHIEVEMENTS
# ══════════════════════════════════════════════════════════════════════════════
def card_achievements(data: dict):
    W, H = 1280, 220
    colors = [SAGE, BUTTER, BLUSH, TANG, "#D7B5F8", "#F5AA68", "#F68E8E", "#9FC8E8"]
    achievements = data.get("achievements", [])
    glyphs = {
        "Pair Extraordinaire": '<circle cx="12" cy="14" r="7"/><circle cx="23" cy="14" r="7"/><path d="M12 14h11"/>',
        "Quickdraw": '<path d="M19 2 7 15h8l-2 9 12-14h-8z"/>',
        "YOLO": '<rect x="5" y="5" width="22" height="22" rx="4"/><circle cx="11" cy="11" r="1" fill="#0F1012"/><circle cx="21" cy="21" r="1" fill="#0F1012"/>',
        "Pull Shark": '<path d="M3 19 14 7l4 5 9-3-7 11H3z"/><path d="m18 12 4 2-3 1"/>',
        "Galaxy Brain": '<path d="M8 24a5 5 0 0 1-1-9 7 7 0 0 1 13-4 5 5 0 0 1 2 9v4z"/><path d="M11 14h2l-1 3h3l-2 4"/>',
        "Starstruck": '<path d="m16 3 4 9 10 1-8 7 2 10-8-5-8 5 2-10-8-7 10-1z"/>',
        "Public Sponsor": '<path d="M16 28 5 18C-2 10 8 2 16 10c8-8 18 0 11 8z"/>',
        "Mars 2020": '<circle cx="16" cy="16" r="6"/><ellipse cx="16" cy="16" rx="14" ry="6" transform="rotate(-35 16 16)"/><circle cx="27" cy="8" r="2"/>',
    }

    if not data.get("achievements_available", False):
        notice = "Achievement data could not be fetched"
    elif not achievements:
        notice = "No public achievements detected"
    else:
        notice = ""

    items = []
    n = len(achievements)
    spacing = W // (n + 1) if n else 0

    for i, ach in enumerate(achievements):
        x = spacing * (i + 1)
        col = colors[i % len(colors)]

        # Hexagon badge
        hex_pts = " ".join(
            f"{x + 50*math.cos(math.radians(60*j-30)):.1f},{90 + 50*math.sin(math.radians(60*j-30)):.1f}"
            for j in range(6)
        )

        spin_in = "" if STATIC else f"""
          <animateTransform attributeName="transform" type="rotate"
            values="0 {x} 90;360 {x} 90" dur="8s" begin="{i*2}s" repeatCount="indefinite"
            calcMode="spline" keySplines="0.4 0 0.2 1"/>"""

        flip = "" if STATIC else f"""
          <animateTransform attributeName="transform" type="rotateY"
            values="0;180;360" dur="5s" begin="{3+i*2}s" repeatCount="indefinite"/>"""

        tier_chip = ""
        if ach.get("tier"):
            tier_chip = f"""
            <rect x="{x+30}" y="45" width="30" height="18" rx="9" fill="{col}"/>
            <text x="{x+45}" y="58" font-family="monospace" font-size="12" font-weight="bold" fill="{BG}" text-anchor="middle">{esc(ach['tier'])}</text>"""

        items.append(f"""
        <g>
          <polygon points="{hex_pts}" fill="{BG}" stroke="{col}" stroke-width="3"/>
          <polygon points="{hex_pts}" fill="{col}" opacity="0.1"/>
          <g transform="translate({x-16},74)" fill="none" stroke="{col}" stroke-width="2"
            stroke-linecap="round" stroke-linejoin="round">{glyphs.get(ach['name'], '<circle cx="16" cy="16" r="10"/>')}</g>
          {tier_chip}
          <text x="{x}" y="160" font-family="monospace" font-size="13" fill="{TEXT}" text-anchor="middle">{esc(ach['name'])}</text>
          {spin_in}
        </g>""")

    title = f'<text x="640" y="30" font-family="monospace" font-size="16" font-weight="bold" fill="{TEXT}" text-anchor="middle">GitHub Achievements</text>'
    message = f'<text x="640" y="130" font-family="monospace" font-size="14" fill="{MUTED}" text-anchor="middle">{esc(notice)}</text>' if notice else ""
    write_card("09-achievements", card_wrap(W, H, title + message + "\n".join(items)))

# ══════════════════════════════════════════════════════════════════════════════
# CARD 10 — COMPETITIVE PROGRAMMING (4 half-ish cards in one)
# ══════════════════════════════════════════════════════════════════════════════
def card_competitive():
    W, H = 1280, 220
    platforms = [
        {"name":"LeetCode",      "icon":"leetcode",     "url":"https://leetcode.com/", "color":TANG},
        {"name":"CodeChef",      "icon":"codechef",     "url":"https://www.codechef.com/", "color":BLUSH},
        {"name":"GeeksforGeeks", "icon":"geeksforgeeks","url":"https://www.geeksforgeeks.org/", "color":SAGE},
        {"name":"HackerRank",    "icon":"hackerrank",   "url":"https://www.hackerrank.com/", "color":BUTTER},
    ]

    items = []
    card_w = W // 4
    for i, p in enumerate(platforms):
        x = i * card_w
        col = p["color"]
        path = get_icon_path(p["icon"])

        shine = "" if STATIC else f"""
          <rect x="{x}" y="0" width="30" height="{H}" fill="url(#shine_{i})" opacity="0.4">
            <animate attributeName="x" values="{x-30};{x+card_w}" dur="3s" begin="{i*0.8}s" repeatCount="indefinite"/>
          </rect>"""

        float_anim = "" if STATIC else f"""
          <animateTransform attributeName="transform" type="translate"
            values="0,0;0,-6;0,0" dur="3s" begin="{i*0.4}s" repeatCount="indefinite"/>"""

        items.append(f"""
        <a href="{esc(p['url'])}" target="_blank">
          <rect x="{x+4}" y="4" width="{card_w-8}" height="{H-8}" rx="14" fill="{col}" opacity="0.9"/>
          <!-- Faded logo watermark -->
          <g transform="translate({x+card_w//2-40},{H//2-40}) scale(3.33)" opacity="0.12">
            <path d="{esc(path)}" fill="{BG}"/>
          </g>
          {shine}
          <g>
            {float_anim}
            <text x="{x+card_w//2}" y="80" font-family="monospace" font-size="20" font-weight="bold"
              fill="{BG}" text-anchor="middle">{esc(p['name'])}</text>
            <text x="{x+card_w//2}" y="108" font-family="monospace" font-size="14"
              fill="{BG}" text-anchor="middle" opacity="0.8">Profile stats not configured</text>
          </g>
          <line x1="{x+20}" y1="{H-32}" x2="{x+card_w-20}" y2="{H-32}" stroke="{BG}" stroke-width="2" opacity="0.45"/>
          <defs>
            <linearGradient id="shine_{i}" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stop-color="white" stop-opacity="0"/>
              <stop offset="50%" stop-color="white" stop-opacity="0.5"/>
              <stop offset="100%" stop-color="white" stop-opacity="0"/>
            </linearGradient>
          </defs>
        </a>""")

    title = f'<text x="640" y="-5" display="none"/>'  # no title needed, cards speak
    write_card("10-competitive", card_wrap(W, H, "\n".join(items)))

# ══════════════════════════════════════════════════════════════════════════════
# CARD 11 — PROJECT CARDS
# ══════════════════════════════════════════════════════════════════════════════
def card_projects():
    W, H = 1280, 220
    items = []
    cw = W // 4

    for i, p in enumerate(PROJECTS):
        x = i * cw
        col = p["color"]
        tech_text = " · ".join(p["tech"])

        items.append(f"""
        <a href="{esc(p['url'])}" target="_blank">
          <rect x="{x+4}" y="4" width="{cw-8}" height="{H-8}" rx="14" fill="{BG}" stroke="{col}" stroke-width="2"/>
          <!-- Language pill -->
          <rect x="{x+16}" y="22" width="90" height="20" rx="10" fill="{col}" opacity="0.2"/>
          <text x="{x+61}" y="36" font-family="monospace" font-size="11" fill="{col}" text-anchor="middle">{esc(p['lang'])}</text>
          <!-- Public chip -->
          <rect x="{x+118}" y="22" width="52" height="20" rx="10" fill="{BORDER}"/>
          <text x="{x+144}" y="36" font-family="monospace" font-size="11" fill="{MUTED}" text-anchor="middle">Public</text>
          <!-- Name -->
          <text x="{x+16}" y="75" font-family="monospace" font-size="16" font-weight="bold" fill="{TEXT}">{esc(p['name'][:22])}</text>
          <!-- Description (2 lines) -->
          <text x="{x+16}" y="98" font-family="monospace" font-size="12" fill="{MUTED}">{esc(p['desc'][:36])}</text>
          <text x="{x+16}" y="114" font-family="monospace" font-size="12" fill="{MUTED}">{esc(p['desc'][36:72])}</text>
          <!-- Tech logos/pills -->
          <text x="{x+16}" y="155" font-family="monospace" font-size="12" fill="{col}">{esc(tech_text)}</text>
          <!-- Hover line -->
          <line x1="{x+16}" y1="{H-20}" x2="{x+cw-16}" y2="{H-20}" stroke="{col}" stroke-width="2" opacity="0.4"/>
        </a>""")

    write_card("11-projects", card_wrap(W, H, "\n".join(items)))

# ══════════════════════════════════════════════════════════════════════════════
# CARD 12 — LINKS + FOOTER
# ══════════════════════════════════════════════════════════════════════════════
def card_links():
    W, H = 1280, 180
    items = []
    n = len(LINKS)
    btn_w = int(W * 0.134)
    spacing = (W - n * btn_w) // (n + 1)

    for i, lnk in enumerate(LINKS):
        x = spacing + i * (btn_w + spacing)
        col = TANG
        path = get_icon_path(lnk["icon"])

        glow = "" if STATIC else f"""
          <animate attributeName="opacity" values="0;0.5;0" dur="3s" begin="{i*0.4}s" repeatCount="indefinite"/>"""

        items.append(f"""
        <a href="{esc(lnk['url'])}" target="_blank">
          <rect x="{x}" y="20" width="{btn_w}" height="90" rx="12" fill="{BG}" stroke="{BORDER}" stroke-width="1.5"/>
          <g transform="translate({x+btn_w//2-12},{40})">
            <path d="{esc(path)}" fill="{col}" transform="scale(1)"/>
          </g>
          <text x="{x+btn_w//2}" y="128" font-family="monospace" font-size="13" fill="{TEXT}" text-anchor="middle">{esc(lnk['label'])}</text>
          <!-- Glow underline -->
          <rect x="{x+10}" y="110" width="{btn_w-20}" height="2" rx="1" fill="{col}" opacity="0">
            {glow}
          </rect>
        </a>""")

    # Typewriter footer
    footer_text = "Thanks for stopping by — let's build something that scales."
    footer_anim = "" if STATIC else """
      <animate attributeName="opacity" values="0;1" dur="2s" fill="freeze"/>"""

    footer = f"""
    <text x="640" y="162" font-family="monospace" font-size="14" fill="{MUTED}" text-anchor="middle" opacity="{1 if STATIC else 0}">
      {esc(footer_text)}
      {footer_anim}
    </text>"""

    write_card("12-links", card_wrap(W, H, "\n".join(items) + footer))

# ══════════════════════════════════════════════════════════════════════════════
# README
# ══════════════════════════════════════════════════════════════════════════════
def write_readme():
    cards_path = "profile/cards"
    readme = f"""<div align="center">

<!-- Header -->
<img src="{cards_path}/01-header.svg" width="100%" alt="Header"/>

<!-- About -->
<img src="{cards_path}/02-about.svg" width="100%" alt="About Me"/>

<!-- Tech Stack -->
<img src="{cards_path}/03-tech-stack.svg" width="100%" alt="Tech Stack"/>

<!-- Stats + Languages (half cards) -->
<img src="{cards_path}/04a-stats.svg" width="49%" alt="GitHub Stats"/>
<img src="{cards_path}/04b-languages.svg" width="49%" alt="Languages"/>

<!-- Streak -->
<img src="{cards_path}/05-streak.svg" width="100%" alt="Streak"/>

<!-- Contribution Tetris -->
<img src="{cards_path}/06-tetris.svg" width="100%" alt="Contribution Grid"/>

<!-- Activity Ribbon -->
<img src="{cards_path}/07-activity.svg" width="100%" alt="Activity"/>

<!-- Trophies -->
<img src="{cards_path}/08-trophies.svg" width="100%" alt="Trophies"/>

<!-- Achievements -->
<img src="{cards_path}/09-achievements.svg" width="100%" alt="Achievements"/>

<!-- Competitive Programming -->
<img src="{cards_path}/10-competitive.svg" width="100%" alt="Competitive Programming"/>

<!-- Projects -->
<img src="{cards_path}/11-projects.svg" width="100%" alt="Projects"/>

<!-- Links -->
<img src="{cards_path}/12-links.svg" width="100%" alt="Links"/>

</div>
"""
    (ROOT.parent / "README.md").write_text(readme, encoding="utf-8")
    print("  OK README.md")

# ══════════════════════════════════════════════════════════════════════════════
# GITHUB ACTION
# ══════════════════════════════════════════════════════════════════════════════
def write_action():
    action = """name: Render Profile Cards

on:
  schedule:
    - cron: '0 6 * * *'   # daily at 06:00 UTC
  workflow_dispatch:
  push:
    paths:
      - 'profile/**'

permissions:
  contents: write

jobs:
  render:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'

      - name: Install dependencies
        run: pip install fonttools pillow

      - name: Render cards
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: python profile/render.py

      - name: Commit cards if changed
        run: |
          git config user.name  "github-actions[bot]"
          git config user.email "github-actions[bot]@users.noreply.github.com"
          git add profile/cards/
          git diff --cached --quiet || git commit -m "chore: refresh profile cards [skip ci]"
          git push
"""
    action_path = ROOT.parent / ".github" / "workflows" / "profile-cards.yml"
    action_path.parent.mkdir(parents=True, exist_ok=True)
    action_path.write_text(action, encoding="utf-8")
    print("  OK .github/workflows/profile-cards.yml")

# ══════════════════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════════════════
def main():
    print("Rendering GitHub Profile Cards for @Veenbreeze...\n")
    print("Fetching GitHub data...")
    data = fetch_data()
    print(f"   followers={data['followers']}, repos={data['repos']}, stars={data['stars']}\n")

    print("Rendering cards...")
    card_header(data)
    card_about()
    card_tech_stack()
    card_stats(data)
    card_languages(data)
    card_streak(data)
    card_tetris(data)
    card_activity(data)
    card_trophies(data)
    card_achievements(data)
    card_competitive()
    card_projects()
    card_links()

    print("\nWriting README.md...")
    write_readme()
    write_action()

    print("\nAll done! Files ready to push:")
    print("   profile/render.py")
    print("   profile/cards/   (13 SVG cards)")
    print("   README.md")
    print("   .github/workflows/profile-cards.yml")

if __name__ == "__main__":
    main()
