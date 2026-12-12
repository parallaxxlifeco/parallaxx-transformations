"""
audio_series.py -- the two audio-series pages (WS14, Daniel, 12 Dec 2026).

  /the-reconnected-man-audio-series/
  /the-reconnected-woman-audio-series/

A lead magnet in its own right: the series as a gift, for anyone who wants it,
without registering for a session. Each page plays the programme page's public
sample episode (SAMPLE_EPISODES in build-site.py, the same file in /audio/),
lists the themes from the real episode titles (packages/courses/SESSION-AUDIO.md
and scripts/session-audio-lib.mjs in parallaxx-engine), and carries the engine's
form for it (packages/forms/snippets/<slug>.html in parallaxx-engine: first name,
email, the hidden bot trap). On submit the engine tags the person, adds them to
the list and sends the claim-link gift email straight away.

Indexed, in the sitemap. JSON-LD: the WebPage, a PodcastSeries for the series,
the sample as its AudioObject, and the Organization and Person nodes the rest
of the site uses.

TO CHANGE THE FORM: change content/forms/<slug>.yaml in parallaxx-engine, run
node packages/forms/scripts/build-snippets.mjs there, and paste the new snippet
into migration/forms/<slug>.html here.
"""

import html
import pathlib

HERE = pathlib.Path(__file__).resolve().parent

PAGES = [
    dict(
        slug="rm-audio-series",
        path="/the-reconnected-man-audio-series",
        programme="/the-reconnected-man",
        name="The Reconnected Man",
        title="The Reconnected Man Audio Series: Free Episodes for Men",
        desc=("Podcast style deep dives of our weekly sessions for men with Daniel Lawson. "
              "Listen to an episode now and get the full Reconnected Man audio series free."),
        hero="/assets/img/rm-hero.jpg",
        lede=("Every week a group of men get together with me to talk about what they want, "
              "and why it's been so much easier to keep providing for everyone than to ask "
              "for it. These episodes are podcast style deep dives of those sessions, with "
              "plenty of value in unpacking what was shared and the patterns behind them. "
              "The full series is yours to keep."),
        listen="Put one on in the car or at the gym and start with whichever title catches you.",
        sample=dict(file="/audio/reconnected-man-summary.mp3", title="Why You Use Productivity to Hide",
                    mins="18 min", note="What might your productivity be hiding? The smallest rep is how any practice gets built, and this one closes on my elevator story."),
        themes=[
            ("Foundations", ["The Return of the Reconnected Man: Acceptance, Feedback, and the Voice That Goes Quiet"]),
            ("Needs", ["Time for Yourself: The Smallest Rep, the Addiction to Productivity, and the Elevator",
                       "What Have You Got Very Good at Not Needing?"]),
            ("Emotions", ["From Checklist to Felt Experience: How Do You Want to Feel?",
                          "Feel More, Not Better: Grief, the Fear Spiral, and the UPW Debrief"]),
            ("Self-Acknowledgement", ["Learning to Receive, Success as Progress, and the Discomfort of Doing Nothing"]),
            ("Personal Responsibility", ["Take Your Own Advice: Leaving the Business, the Silence, and the Rocks That Never Move",
                                         "A Million Bloody Excuses: Asking for Your Birthday, Stopping the Small Game, and the Family Question"]),
        ],
        count="16 episodes",
        close=("And if it resonates, The Reconnected Man is where we have these conversations "
               "together, every week."),
    ),
    dict(
        slug="rw-audio-series",
        path="/the-reconnected-woman-audio-series",
        programme="/the-reconnected-woman",
        name="The Reconnected Woman",
        title="The Reconnected Woman Audio Series: Free Episodes for Women",
        desc=("Podcast style deep dives of our weekly sessions for women with Daniel Lawson. "
              "Listen to an episode now and get the full Reconnected Woman audio series free."),
        hero="/assets/img/rw-hero-circle.jpg",
        lede=("Every week a group of women get together with me to talk about what they want, "
              "and why it keeps ending up at the bottom of the list while everyone else gets "
              "looked after first. These episodes are podcast style deep dives of those "
              "sessions, with plenty of value in unpacking what was shared and the patterns "
              "behind them. The full series is yours to keep."),
        listen="Put one on for a walk or a drive and start with whichever title catches you.",
        sample=dict(file="/audio/reconnected-woman-summary.mp3", title="Putting Your Own Needs First",
                    mins="11 min", note="How managing everyone else's needs can leave you out of touch with your own, and why acknowledgement built on evidence works where affirmations don't."),
        themes=[
            ("Foundations", ["What Being a Reconnected Woman Means, and the Standards",
                             "Self-Acknowledgement, Surrender and Saying No"]),
            ("Self-Recognition", ["Who You're Becoming, and Self-Recognition for Unconditional Worth",
                                  "The First Hot Seats: Deservingness and the Raised Voice"]),
            ("Personal Responsibility", ["Responsible for the Response, Not the Outcome",
                                         "Hot Seats: The Cycle, the Giver, and Unexpressed Expectations"]),
            ("Personal Needs", ["Open Session: What I've Been Telling Myself I'm Fine Without",
                                "Where Needs Go: Strategies, Mirroring and the Three Steps"]),
        ],
        count="13 episodes",
        close=("And if it resonates, The Reconnected Woman is where we have these conversations "
               "together, every week."),
    ),
]

CSS = r"""
:root{--navy:#04122A;--black:#061938;--card:#0A1D3C;--border:#1B2C46;--cream:#F1ECE1;
 --coral:#FF501F;--coral-lift:#FF6A3D;--gold:#E8C65F;--mist:#B1BFD7;--slate:#7C89A3;
 --head:'Poppins',system-ui,-apple-system,sans-serif;--body:'Montserrat',system-ui,-apple-system,sans-serif;
 --gut:clamp(16px,4vw,52px)}
*{box-sizing:border-box}
html,body{margin:0;background:var(--navy);color:var(--mist)}
body{font:400 16px/1.65 var(--body);-webkit-font-smoothing:antialiased}
.as-sec{padding:clamp(48px,6vw,88px) var(--gut)}
.as-in{max-width:1120px;margin:0 auto}
.ey{font:800 .66rem/1 var(--head);letter-spacing:.24em;text-transform:uppercase;color:var(--gold);margin:0 0 14px}
h1,h2,h3{font-family:var(--head);margin:0;color:var(--cream);text-wrap:balance}
h2{font-size:clamp(26px,3.2vw,38px);font-weight:700;letter-spacing:-.02em;line-height:1.15}
a{color:var(--cream)}
#as-hero{padding-top:clamp(110px,12vw,150px);position:relative;overflow:hidden;
 background:radial-gradient(120% 90% at 30% 10%,#0A2148 0%,#061938 46%,#030C1E 100%)}
#as-hero .bg{position:absolute;inset:0;background-size:cover;background-position:center 30%;opacity:.22}
#as-hero .bg::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,#061938 30%,rgba(6,25,56,.4))}
#as-hero .grid{position:relative;display:grid;grid-template-columns:1.05fr .95fr;gap:clamp(28px,4vw,64px);align-items:start}
#as-hero h1{font-size:clamp(38px,5.6vw,66px);font-weight:700;line-height:1.02;letter-spacing:-.03em}
#as-hero h1 small{display:block;font-size:.32em;font-weight:600;letter-spacing:.2em;text-transform:uppercase;color:var(--mist);margin-bottom:10px}
#as-hero h1 b{color:var(--gold);font-weight:700}
#as-hero h1 i{display:block;font-style:normal;font-size:.5em;font-weight:500;color:var(--cream);letter-spacing:-.01em;margin-top:8px}
.lede{font-size:clamp(16px,1.45vw,18px);line-height:1.65;margin:22px 0 0;max-width:52ch}
.player{margin-top:28px;background:var(--card);border:1px solid var(--border);border-radius:6px;padding:18px 18px 14px}
.player .t{font:600 1.02rem/1.35 var(--head);color:var(--cream);margin:0}
.player .m{font-size:.8rem;color:var(--slate);margin:2px 0 12px;letter-spacing:.04em}
.player audio{width:100%;display:block}
.player .n{font-size:.88rem;margin:12px 0 0}
.formbox{background:var(--black);border:1px solid var(--border);border-top:3px solid var(--gold);border-radius:6px;padding:clamp(22px,3vw,34px)}
.formbox h2{font-size:clamp(22px,2.4vw,28px)}
.formbox p.s{margin:10px 0 18px;font-size:.95rem}
.themes{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:16px;margin-top:26px;padding:0;list-style:none}
.themes li{background:var(--card);border:1px solid var(--border);border-radius:6px;padding:18px 20px}
.themes h3{font-size:.72rem;font-weight:800;letter-spacing:.2em;text-transform:uppercase;color:var(--gold);margin-bottom:10px}
.themes ul{margin:0;padding:0 0 0 18px}
.themes ul li{background:none;border:0;padding:0 0 6px;font-size:.92rem;color:var(--cream)}
.intro2{max-width:62ch;margin-top:12px}
#as-close{background:#030C1E;text-align:left}
#as-close p{max-width:60ch}
.btn{display:inline-flex;align-items:center;gap:10px;font:700 .76rem/1 var(--head);letter-spacing:.13em;
 text-transform:uppercase;text-decoration:none;background:var(--coral);color:#fff;padding:16px 26px;border-radius:2px}
.btn:hover,.btn:focus-visible{background:var(--coral-lift)}
@media(max-width:900px){#as-hero .grid{grid-template-columns:1fr}}
"""


def _jsonld(p, origin, org_id, person_id):
    canonical = origin + p["path"] + "/"
    series_id = canonical + "#series"
    return [
        {"@type": "WebPage", "@id": canonical + "#webpage", "url": canonical,
         "name": p["title"], "description": p["desc"], "inLanguage": "en",
         "isPartOf": {"@id": org_id}, "author": {"@id": person_id},
         "publisher": {"@id": org_id}, "mainEntity": {"@id": series_id},
         "primaryImageOfPage": origin + p["hero"]},
        {"@type": "PodcastSeries", "@id": series_id, "url": canonical,
         "name": p["name"] + " audio series",
         "description": ("Podcast style deep dive reviews of the weekly " + p["name"]
                         + " sessions with Daniel Lawson."),
         "author": {"@id": person_id}, "publisher": {"@id": org_id},
         "inLanguage": "en", "isAccessibleForFree": True, "image": origin + p["hero"],
         "about": [{"@type": "Thing", "name": t} for t, _ in p["themes"]],
         "subjectOf": {"@id": origin + p["programme"] + "/#webpage"},
         "associatedMedia": {
             "@type": "AudioObject", "@id": canonical + "#sample-episode",
             "name": p["sample"]["title"], "description": p["sample"]["note"],
             "contentUrl": origin + p["sample"]["file"], "encodingFormat": "audio/mpeg",
             "inLanguage": "en", "isAccessibleForFree": True,
             "author": {"@id": person_id}, "publisher": {"@id": org_id}}},
    ]


def build(ctx, dist):
    """Write both pages. Returns their URLs for the sitemap."""
    e = lambda s: html.escape(s, quote=True)
    urls = []
    for p in PAGES:
        form = (HERE / "forms" / f"{p['slug']}.html").read_text(encoding="utf-8")
        canonical = ctx["origin"] + p["path"] + "/"
        first, rest = p["name"].split(" ", 1)[1].split(" ", 1)  # "Reconnected", "Man"
        themes = "".join(
            f'<li><h3>{e(t)}</h3><ul>' + "".join(f"<li>{e(x)}</li>" for x in eps) + "</ul></li>"
            for t, eps in p["themes"])
        page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(p['title'])} | Parallaxx Transformations</title>
<meta name="description" content="{e(p['desc'])}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Parallaxx Transformations">
<meta property="og:url" content="{canonical}">
<meta property="og:title" content="{e(p['title'])}">
<meta property="og:description" content="{e(p['desc'])}">
<meta property="og:image" content="{ctx['origin'] + p['hero']}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.png">
<meta name="theme-color" content="#061938">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700;800&family=Poppins:wght@500;600;700&display=swap" rel="stylesheet">
<style>{CSS}</style>
{ctx['dump_schema'](_jsonld(p, ctx['origin'], ctx['org_id'], ctx['person_id']))}
{ctx['analytics_head']}
</head>
<body>
<parallaxx-nav></parallaxx-nav>
<main>
<section class="as-sec" id="as-hero"><div class="bg" style="background-image:url('{p['hero']}')"></div><div class="as-in grid">
  <div>
    <p class="ey">Free audio series</p>
    <h1><small>The</small><b>{e(first)}</b> {e(rest)}<i>The audio series</i></h1>
    <p class="lede">{e(p['lede'])}</p>
    <div class="player">
      <p class="t">{e(p['sample']['title'])}</p>
      <p class="m">Sample episode · {e(p['sample']['mins'])}</p>
      <audio controls preload="none" src="{p['sample']['file']}"></audio>
      <p class="n">{e(p['sample']['note'])}</p>
    </div>
  </div>
  <div class="formbox" id="get-the-series">
    <h2>Get the full series</h2>
    <p class="s">Pop your name and email in and I'll send you a link that takes you straight in. {e(p['listen'])}</p>
    {form}
  </div>
</div></section>
<section class="as-sec" id="as-themes"><div class="as-in">
  <p class="ey">{e(p['count'])} and growing</p>
  <h2>What the episodes cover</h2>
  <p class="intro2">There's a range of topics to choose from, with new themes being added each week. A few of the titles:</p>
  <ul class="themes">{themes}</ul>
</div></section>
<section class="as-sec" id="as-close"><div class="as-in">
  <p>{e(p['close'])} <a href="{p['programme']}/">Check it out</a>.</p>
  <a class="btn" href="#get-the-series">Send me the series</a>
</div></section>
</main>
<parallaxx-footer></parallaxx-footer>
<script src="/parallaxx-nav.js"></script>
<script src="/parallaxx-footer.js"></script>
{ctx['analytics_body']}
</body>
</html>
"""
        out = dist / p["path"].strip("/") / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page, encoding="utf-8")
        urls.append(p["path"] + "/")
    return urls
