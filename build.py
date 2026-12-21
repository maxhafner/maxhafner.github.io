"""Builds the website's HTML pages from the project list below.

Run:  python3 build.py   (writes index.html and one page per project)
Edit the PROJECTS list to change text; the pages share style.css.
"""
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EMAIL = "maxhafner@uchicago.edu"
# Changes whenever style.css changes, so browsers do not keep an old cached copy.
import hashlib
JS_VERSION = hashlib.md5((Path(__file__).resolve().parent / "strip.js").read_bytes()).hexdigest()[:8]
CSS_VERSION = hashlib.md5((Path(__file__).resolve().parent / "style.css").read_bytes()).hexdigest()[:8]

PROJECTS = [
    {
        "slug": "sensor-network",
        "title": "Wireless Occupancy Sensor Network",
        "label": "Sensor Network",
        "when": "Summer 2026",
        "where": "Niemeyer Lab, UC Berkeley · Undergraduate Research Intern",
        "teaser": "Wireless sensors that notice when someone sits down in a chair, part of an installation about the Sacramento River.",
        "card": {"img": "sensor-board.jpg", "alt": "ESP32 board with a motion sensor attached"},
        "body": [
            "A network of seven battery-powered sensors that detects in real time whether someone is sitting in a chair. Each chair has an ESP32 microcontroller and a motion sensor. The chairs send their data wirelessly to a central hub, which passes it to a computer that logs it and drives a display.",
            "The sensors control a display of the Sacramento River in the lab. Each of the seven chairs stands for one period in the river's history, from Yurok kinship to AI extraction. Sitting in a chair brings its period to the front of the display, and the more chairs are taken, the faster the water moves. I wrote the controller that turns the sensor data into these commands and sends them to the screens 60 times per second, and a monitor program that shows what is being sent.",
            "I designed and built the hardware and the software. Most of the work was testing: checking whether the system really did what I thought it did, finding why some chairs stopped sending data, and changing the design until the detection was reliable.",
        ],
        "results": [
            "100% detection accuracy with no false alarms in final testing.",
            "Data traffic reduced by a factor of 12 with no loss in accuracy.",
            "Lead developer on a three-person team, with 76% of the code commits.",
            "Received a return offer from the lab director for summer 2027.",
        ],
        "figs": [
            ("sensor-board.jpg", "One chair node: an ESP32 board with the motion sensor."),
            ("sensor-workbench.jpg", "Testing at the workbench, with live sensor data on the laptop."),
        ],
        "tech": "ESP32, C++, ESP-NOW, Python, UDP",
    },
    {
        "slug": "drone",
        "title": "Autonomous Micro-Drone",
        "label": "Autonomous Drone",
        "when": "July to August 2025",
        "where": "ETH Zurich",
        "teaser": "A small drone that spots obstacles and flies around them on its own. Built with a partner at ETH Zurich.",
        "card": {"img": "drone.jpg", "alt": "The micro-drone on a lab table with its lights on"},
        "body": [
            "In a team of two, we built, programmed and tested a micro-drone that detects obstacles and flies around them without a pilot.",
            "The drone reads its sensors and adjusts its four motors in real-time control loops. We tested it indoors and tuned it step by step until it flew reliably.",
        ],
        "results": [],
        "figs": [
            ("drone.jpg", "The micro-drone."),
            ("drone-lab.jpg", "Testing the drone in the lab at ETH Zurich."),
        ],
        "tech": "Python, C++",
    },
    {
        "slug": "swiss-votes",
        "title": "Swiss Referendum Forecast Model",
        "label": "Swiss Vote Forecasts",
        "when": "November 2026",
        "where": "Personal Project",
        "teaser": "A model that forecasts Swiss votes. It starts from the latest polls, corrects them by the type of vote based on how far polls missed in past votes, and turns the remaining error into a chance that the vote passes. I used it to check the odds on Polymarket.",
        "card": {"img": "swiss-votes-chart.svg", "alt": "Chart of final poll against actual result for Swiss votes", "fit": "contain"},
        "body": [
            "A model that forecasts the yes share of Swiss federal votes from opinion polls. It uses every federal vote since 1848 and the published polls since 2014.",
            "Polls are not equally accurate for every kind of vote. Popular initiatives usually lose support in the last weeks before the vote, so the model corrects the final poll by vote type. A second part of the model predicts the result in each canton.",
        ],
        "results": [
            "Since 2015, 44 of 48 popular initiatives finished below their final poll.",
            "On the last 10 Swiss votes listed on Polymarket, the model scored a Brier score of 0.049, against 0.059 for the market price at the same time. With only 10 votes, this difference is not statistically conclusive.",
            "Averaging two canton methods cut the canton error from 4.7 to 3.5 percentage points.",
        ],
        "figs": [
            ("swiss-votes-chart.svg", "Final poll against actual result for 96 federal votes since 2015. Points below the dashed line did worse than their poll."),
        ],
        "figclass": "wide",
        "tech": "Python, pandas",
    },
    {
        "slug": "polygon-vortices",
        "title": "Spinning Polygons",
        "label": "Spinning Polygons",
        "when": "December 2023",
        "where": "Senior Thesis",
        "teaser": "My senior thesis: spinning water in a bucket until it forms triangles, squares and pentagons.",
        "card": {"img": "vortex-square.jpg", "alt": "View from above into spinning water with a square-shaped surface"},
        "body": [
            "When the bottom plate of a water-filled cylinder spins fast enough, the water surface can form a polygon instead of a circle. A similar effect is one proposed explanation for the hexagon at Saturn's north pole.",
            "I built two setups with a motor-driven bottom plate, calibrated the motor's rotation frequency against its voltage, and measured which shapes appear for different plate sizes, water heights and speeds. I compared the results with a model of the water surface and of the energy in the system.",
        ],
        "results": [
            "The larger setup produced ellipses, triangles, squares and pentagons.",
            "Higher rotation frequencies and larger setups produce polygons with more corners.",
            "56-page written thesis in English.",
        ],
        "figs": [
            ("vortex-setup.jpg", "The larger setup: cylinder, motor and power supply."),
            ("vortex-square.jpg", "A square forming on the water surface, seen from above."),
            ("saturn-hexagon.jpg", "The hexagon at Saturn's north pole, seen by the Cassini spacecraft in 2009. Image: NASA/JPL-Caltech/Space Science Institute."),
        ],
        "tech": "Experimental Physics, Data Analysis",
    },
    {
        "slug": "great-lakes",
        "title": "Great Lakes Ice Watch",
        "label": "Great Lakes Ice Watch",
        "when": "February 2026",
        "where": "Personal Project",
        "teaser": "A website that pulls the ice cover of the Great Lakes every day.",
        "card": {"img": "great-lakes-screenshot.jpg", "alt": "Great Lakes Ice Watch showing ice cover for each lake"},
        "body": [
            "A website that shows the current ice cover of each of the five Great Lakes, using daily data from NOAA's Great Lakes Environmental Research Laboratory. Each lake is drawn in its own shape and fills with ice according to the latest percentage.",
            "The page also shows the history for the season and the change over the last 7 days.",
            "In December 2026 the page stopped working for two reasons. NOAA renamed the column for Lake Ontario, and it put a bot check in front of its data server, so browsers can no longer load the data directly. I changed the page to read a small data file that a GitHub Actions job downloads from NOAA once a day.",
        ],
        "results": [],
        "figs": [
            ("great-lakes-screenshot.jpg", "The page in December 2026, at the start of the ice season."),
        ],
        "figclass": "wide",
        "tech": "JavaScript, HTML, CSS, Python, GitHub Actions",
        "links": [("Open Great Lakes Ice Watch", "great-lakes/index.html"), ("Code on GitHub", "https://github.com/maxhafner/personal_projects/tree/main/great-lakes-ice-site")],
    },
    {
        "slug": "final-table",
        "title": "Final Table: A Poker Training App",
        "label": "Final Table",
        "when": "November 2026",
        "where": "Personal Project",
        "teaser": "A poker app my friends use to learn and practice poker.",
        "card": {"img": "final-table-table.jpg", "alt": "Final Table app: a poker table with six players, the player's cards and the coach panel"},
        "body": [
            "A Mac app for practicing tournament No-Limit Hold'em against seven types of computer players, with a coach that gives tips before each decision. It simulates a full 100-player tournament around your own table.",
        ],
        "results": [
            "Tested the coach in 1,500 simulated tournaments per playing style. It clearly beats a player who calls everything, but its edge over solid play is within the margin of error.",
        ],
        "figs": [
            ("final-table-table.jpg", "A Sit & Go table. The coach panel is on the right, and the labels next to the player's seat describe the hand and the position."),
            ("final-table-menu.jpg", "The start menu: a daily practice lesson, or a full tournament with a chosen table size, bot skill, blind speed and amount of coaching."),
        ],
        "figclass": "wide",
        "tech": "JavaScript, HTML",
    },
    {
        "slug": "chess-engine",
        "title": "Chess Engine",
        "label": "Chess Engine",
        "when": "2024 to 2025",
        "where": "Personal Project",
        "teaser": "A chess engine in Python with a playable board. It plays at about 1200 Elo.",
        "card": {"img": "chess-engine-window.png", "alt": "The chess engine's pygame window: a board in an Italian Game position, an evaluation bar, an evaluation graph and the move list", "fit": "contain"},
        "body": [
            "A chess engine I wrote in Python, with its own evaluation function and search, and a pygame board to play against it.",
            "I tested its strength with Elo benchmarks and kept improving the evaluation. I studied the source code of Stockfish, the strongest open-source engine, as a reference.",
        ],
        "results": [
            "Tested rating: about 1200 Elo.",
        ],
        "figs": [
            ("chess-engine-window.png", "The pygame window: board, evaluation bar, evaluation graph and move list."),
        ],
        "figclass": "wide",
        "tech": "Python, pygame",
    },
]

SMALLER = [
    ("rem and umail", "Two command-line tools I use every day. <code>rem</code> manages Apple Reminders from the terminal and answers in about 0.1 seconds, where the scripted alternative takes 4 to 10 seconds. <code>umail</code> searches and reads my university email from the Mac's local mail index in under 2 seconds.", "Swift, Python"),
    ("MiniLang", "An interpreter for a small programming language, with a lexer, parser and interactive prompt, in one Python file.", "Python"),
    ("PondWorld", "A predator and prey simulation in the terminal, where fish, sharks and algae compete for energy.", "Python"),
]

COURSES_UCHICAGO = [
    "CMSC 14100 and 14200: Introduction to Computer Science I and II",
    "CMSC 14300: Systems Programming I",
    "ECON 20000: Elements of Economic Analysis I",
    "MATH 15200 and 15300: Calculus II and III",
]
COURSES_UZH = [
    "PHY 124: Scientific Computing (spring 2024)",
    "INI 410: Consciousness, from Philosophy to Neuroscience (fall 2023)",
]
OTHER = [
    "National finalist, UBS Case Competition.",
    "ETH Zurich study week in Electrical Engineering and Information Technology, June 2023.",
    "Swiss Olympiad in Informatics, first round, 2023/24.",
    "European Youth Parliament, national selection conference, Basel 2022.",
    "Basic training, Swiss Armed Forces, 2024 to 2025.",
    "UChicago Crew (rowing).",
]



# Max's own text (written 22 Dec 2026). It replaces the teasers and page text above.
MAX_TEXT = {
    "sensor-network": {
        "teaser": "Motion sensors for an installation about the Sacramento River at UC Berkeley.",
        "body": [
            "This project was for an installation about the Sacramento River at the University of California, Berkeley. I was responsible for building sensors that detect whether people are physically present and where they are in the room. These sensors then drive the installation. Each of the seven chairs stands for a period in the river’s history. Sitting in a chair brings its period to the front of the display, and the more chairs are taken, the faster the water moves. I had to learn machine learning concepts, how to work with ESP32 microcontrollers, and how to solder. It took many new ideas and many iterations, but in the end, I managed to get 100% detection accuracy with no false alarms in final testing."
        ]
    },
    "drone": {
        "teaser": "A small drone that spots obstacles and flies around them on its own.",
        "body": [
            "As part of a research project at ETH Zurich, I built an autonomous mini drone in a team of two. We had to learn how to build and program the hardware, how to write the program that makes it fly autonomously with obstacle detection, and how to make the code run fast enough to work on the drone itself in real time. In the end, we managed to get the drone to successfully maneuver through an obstacle course."
        ]
    },
    "swiss-votes": {
        "teaser": "A model that forecasts the results of Swiss elections, based on historical data going back to 1848.",
        "body": [
            "I built a model that takes in all the available polls and how close they are to the vote. Then it looks at how far polls missed in past votes of the same type, since popular initiatives usually lose support before vote day, and corrects the polls by that amount. It uses the size of those past misses to give a chance that the vote passes, and a separate part predicts the result in each canton. I used the model to compare its odds to the market odds on Polymarket and to see whether there was an exploitable difference."
        ]
    },
    "polygon-vortices": {
        "teaser": "My senior thesis: spinning water in a bucket until it forms triangles, squares and pentagons.",
        "body": [
            "For my senior thesis, I worked with the polygons that appear when water is spun at specific frequencies in a cylinder. I had to build the entire experimental setup myself and spent almost the entire summer working on it. I created a mathematical model to predict at which frequencies which polygons would appear, and then used it to explain the hexagon on Saturn's north pole."
        ]
    },
    "great-lakes": {
        "teaser": "A website that pulls the ice cover of the Great Lakes every day.",
        "body": [
            "The website pulls data from NOAA every day, displays how much of each of the Great Lakes is covered with ice, and predicts ice cover over the rest of the year. In December 2026 the page stopped working when NOAA changed its data and added a bot check. I fixed it with a job that downloads the data every day. Created with Codex."
        ]
    },
    "final-table": {
        "teaser": "A poker app my friends use to learn and practice poker.",
        "body": [
            "Final Table is a Mac app for tournament No-Limit Hold’em with seven types of computer players. I wanted to create a poker bot that doesn't just play well, but also stops at critical points to explain your odds, can review your games, and gives you concrete tips on how to improve. Final Table is now used by several of my friends at UChicago to improve their poker game."
        ]
    },
    "chess-engine": {
        "teaser": "A chess engine in Python with a playable board.",
        "body": [
            "I wanted to know how a deterministic chess engine works, so I decided to build one, mostly using YouTube videos and online forums. I kept adding new features and improving it over several months. It finally reached about 1200 Elo. I also created a simple interface using pygame so that it is playable."
        ]
    }
}
for _p in PROJECTS:
    if _p["slug"] in MAX_TEXT:
        _p.update(MAX_TEXT[_p["slug"]])

def page(title, body, desc="Max Hafner, economics and computer science student at the University of Chicago."):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<link rel="stylesheet" href="style.css?v={CSS_VERSION}">
</head>
<body>
<main>
{body}
</main>
</body>
</html>
"""


def item(p):
    """One project on the home page: title, one line, date, then its picture."""
    c = p["card"]
    if "img" in c:
        fit = " contain" if c.get("fit") == "contain" else ""
        pic = f'<img class="item-img{fit}" src="{c["img"]}" alt="{escape(c["alt"])}" loading="lazy">'
    else:
        pic = f'<div class="item-img tile" aria-hidden="true">{c["tile"]}</div>'
    when = f' <span class="item-when">{escape(p["when"])}</span>' if p["when"] else ""
    return f"""<section class="item">
  <h2><a href="{p['slug']}.html">{escape(p['label'])}</a>{when}</h2>
  <p>{escape(p['teaser'])}</p>
  <a class="item-pic" href="{p['slug']}.html">{pic}</a>
</section>"""


def crew():
    """Rowing section; the photo appears once crew.jpg is in the folder."""
    pic = ""
    if (ROOT / "crew.jpg").exists():
        pic = '\n  <div class="item-pic"><img class="item-img" src="crew.jpg" alt="UChicago Crew rowing" loading="lazy"></div>'
    return f"""<section class="item">
  <h2>Rowing</h2>
  <p>I row for UChicago Crew.</p>{pic}
</section>"""


def shot(p, hidden=False):
    """One picture card in the moving strip: picture with a caption, links to the project page."""
    c = p["card"]
    fit = " contain" if c.get("fit") == "contain" else ""
    alt = "" if hidden else escape(c["alt"])
    extra = ' tabindex="-1"' if hidden else ""
    return (f'<a class="shot" href="{p["slug"]}.html"{extra}>'
            f'<img class="shot-img{fit}" src="{c["img"]}" alt="{alt}" loading="lazy">'
            f'<span class="shot-cap">{escape(p["label"])}</span></a>')


def crew_shot():
    return ('<a class="shot" href="crew.html"><img class="shot-img" src="crew.jpg" alt="UChicago Crew rowing" loading="lazy">'
            '<span class="shot-cap">UChicago Crew</span></a>')


def crew_page():
    body = """<p class="back"><a href="index.html">← All projects</a></p>
<header>
  <h1>UChicago Crew</h1>
  <p class="sub">University of Chicago</p>
</header>
<div class="figs wide">
  <figure><img src="crew.jpg" alt="Four UChicago Crew rowers in a boat on the river" loading="lazy"></figure>
</div>
<p>I row for the UChicago Crew team, six mornings a week.</p>
"""
    return page("UChicago Crew · Max Hafner", body, "Max Hafner rows for UChicago Crew.")


def index():
    def thing(p):
        c = p["card"]
        fit = " contain" if c.get("fit") == "contain" else ""
        thumb = (f'<img class="thumb{fit}" src="{c["img"]}" alt="" loading="lazy">' if "img" in c
                 else f'<span class="thumb tile" aria-hidden="true">{c["tile"]}</span>')
        return (f'  <li><a class="thing" href="{p["slug"]}.html">{thumb}'
                f'<span class="thing-text"><strong>{escape(p["label"])}</strong>'
                f'<span>{escape(p["teaser"])}</span></span></a></li>')
    things = "\n".join(thing(p) for p in PROJECTS)
    pics = [p for p in PROJECTS if "img" in p["card"]]
    cards = ([crew_shot()] if (ROOT / "crew.jpg").exists() else []) + [shot(p) for p in pics]
    strip = "\n    ".join(cards)
    strip_copy = strip.replace('<a class="shot"', '<a tabindex="-1" class="shot"')
    body = f"""<header class="hello">
  <h1>Hi, I'm Max.</h1>
  <p class="lead">I'm a second-year student at the University of Chicago. I like Economics, Computer Science, and building cool things.</p>
  <p class="links"><a href="mailto:{EMAIL}">{EMAIL}</a> <span aria-hidden="true">·</span> <a href="Max_Hafner_CV.pdf">CV (PDF)</a></p>
</header>

<ul class="things">
{things}
</ul>

<div class="strip" aria-label="Pictures of my projects">
  <div class="track">
    <div class="set" aria-hidden="true">{strip_copy}</div>
    <div class="set">{strip}</div>
    <div class="set" aria-hidden="true">{strip_copy}</div>
  </div>
</div>
"""
    return page("Max Hafner", body + '<script src="strip.js?v=' + JS_VERSION + '" defer></script>\n')


def project(p):
    paras = "\n".join(f"<p>{escape(x)}</p>" for x in p["body"])
    results = ""
    if p["results"]:
        results = "<h2>Results</h2>\n<ul>\n" + "\n".join(f"  <li>{escape(r)}</li>" for r in p["results"]) + "\n</ul>"
    figs = ""
    if p["figs"]:
        cls = "figs " + p.get("figclass", "")
        figs = f'<div class="{cls.strip()}">\n' + "\n".join(
            f'  <figure><img src="{s}" alt="{escape(cap)}" loading="lazy"><figcaption>{escape(cap)}</figcaption></figure>'
            for s, cap in p["figs"]) + "\n</div>"
    links = ""
    if p.get("links"):
        links = '<p class="tech">' + " · ".join(f'<a href="{u}">{escape(t)}</a>' for t, u in p["links"]) + "</p>"
    meta = escape(p["where"]) + (f" · {escape(p['when'])}" if p["when"] else "")
    body = f"""<p class="back"><a href="index.html">← All projects</a></p>
<header>
  <h1>{escape(p['title'])}</h1>
  <p class="sub">{meta}</p>
</header>
{figs}
{paras}
{results}
<p class="tech">{escape(p['tech'])}</p>
{links}
"""
    return page(f"{p['title']} · Max Hafner", body, p["teaser"])


def about():
    li = lambda xs: "\n".join(f"  <li>{escape(x)}</li>" for x in xs)
    body = f"""<p class="back"><a href="index.html">← Home</a></p>
<header>
  <h1>Coursework and more</h1>
</header>
<h2>University of Chicago</h2>
<ul>
{li(COURSES_UCHICAGO)}
</ul>
<h2>University of Zurich, program for high school students</h2>
<ul>
{li(COURSES_UZH)}
</ul>
<h2>Other</h2>
<ul>
{li(OTHER)}
</ul>
"""
    return page("Coursework and more · Max Hafner", body)


if __name__ == "__main__":
    (ROOT / "index.html").write_text(index(), encoding="utf-8")
    for p in PROJECTS:
        (ROOT / f"{p['slug']}.html").write_text(project(p), encoding="utf-8")
    (ROOT / "crew.html").write_text(crew_page(), encoding="utf-8")
    print("built", 2 + len(PROJECTS), "pages")
