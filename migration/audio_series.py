"""
audio_series.py -- the two audio-series pages (WS14, Daniel, 12 Dec 2026).

  /the-reconnected-man-audio-series/
  /the-reconnected-woman-audio-series/

A lead magnet in its own right: the series as a gift, for anyone who wants it,
without registering for a session. Indexed, in the sitemap.

v2, 13 Dec 2026, mobile first (Daniel: "the mobile is a wall of text"). On a
phone, in order: the headline and one line, the sample as an episode card with a
big play button, the form under a single line, then the themes as tiles (each
opens to its episode titles), two sentences about the sessions, and a closing
button. On a desktop the headline and card sit left, the form right.

The sample is the programme page's public file in /audio/ (SAMPLE_EPISODES in
build-site.py). Theme lines are the hook questions from the episode summaries,
and the titles are the real ones (scripts/session-audio-lib.mjs in
parallaxx-engine). The form is the engine's snippet
(packages/forms/snippets/<slug>.html in parallaxx-engine: first name, email, the
hidden bot trap), copied to migration/forms/. To change the form: change
content/forms/<slug>.yaml there, run node packages/forms/scripts/build-snippets.mjs,
and paste the new snippet into migration/forms/<slug>.html here.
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
        word="Man",
        title="The Reconnected Man Audio Series: Free Episodes for Men",
        desc=("Podcast style deep dives of our weekly sessions for men with Daniel Lawson. "
              "Listen to an episode now and get the full Reconnected Man audio series free."),
        hero="/assets/img/rm-hero.jpg",
        line="Podcast style deep dives of our weekly sessions for men. Yours free, to keep.",
        about=("Every week men get together with me to talk about what they want, and why "
               "it's been so much easier to keep providing for everyone than to ask for it. "
               "These episodes unpack what was shared and the patterns behind it, so put one "
               "on in the car or at the gym and start with whichever title catches you."),
        sample=dict(file="/audio/reconnected-man-summary.mp3",
                    title="Why You Use Productivity to Hide", mins="18 min", secs=1090),
        themes=[
            ("Needs", "What have you got very good at not needing?", [
                "Time for Yourself, Stories We Hide Behind, and Dates With No Spark",
                "Know What You Want and Ask: Curiosity Over Fear, and the Next Chapter",
                "Filling Your Own Cup: Validation, Closeness, and the Pizza Analogy",
                "Time for Yourself: The Smallest Rep, the Addiction to Productivity, and the Elevator",
                "Making Time for What Matters: The Airport Pickup, a Future You Can't Control, and Action Before Identity",
                "Open Session: What Have You Got Very Good at Not Needing?"]),
            ("Emotions", "What if the goal is to feel more, rather than better?", [
                "From Checklist to Felt Experience: How Do You Want to Feel?",
                "Feel More, Not Better: Grief, the Fear Spiral, and the UPW Debrief",
                "Noticing the Feeling: Asking for Help, 'I Don't Give a F*', and the Coffee Date"]),
            ("Self-Acknowledgement", "How comfortable are you receiving?", [
                "Learning to Receive, Success as Progress, and the Discomfort of Doing Nothing",
                "Acknowledgements With Intention: Asking From the Heart, the Easiest Excuse, and Living the Dream"]),
            ("Personal Responsibility", "Would you take your own advice?", [
                "The First Hot Seats: Good Enough to Start, Delegation, and Comfort",
                "Take Your Own Advice: Leaving the Business, the Silence, and the Rocks That Never Move",
                "Owning the Language: The Truth Under the Bullshit, Whose Feedback Counts, and the Sick Days Never Taken",
                "A Million Bloody Excuses: Asking for Your Birthday, Stopping the Small Game, and the Family Question"]),
            ("Foundations", "What do you do when your way of relaxing stops working?", [
                "The Return of the Reconnected Man: Acceptance, Feedback, and the Voice That Goes Quiet"]),
        ],
        close="If it resonates, come and join us at the next open session.",
    ),
    dict(
        slug="rw-audio-series",
        path="/the-reconnected-woman-audio-series",
        programme="/the-reconnected-woman",
        name="The Reconnected Woman",
        word="Woman",
        title="The Reconnected Woman Audio Series: Free Episodes for Women",
        desc=("Podcast style deep dives of our weekly sessions for women with Daniel Lawson. "
              "Listen to an episode now and get the full Reconnected Woman audio series free."),
        hero="/assets/img/rw-hero-circle.jpg",
        line="Podcast style deep dives of our weekly sessions for women. Yours free, to keep.",
        about=("Every week women get together with me to talk about what they want, and why "
               "it keeps ending up at the bottom of the list while everyone else gets looked "
               "after first. These episodes unpack what was shared and the patterns behind it, "
               "so put one on for a walk or a drive and start with whichever title catches you."),
        sample=dict(file="/audio/reconnected-woman-summary.mp3",
                    title="Putting Your Own Needs First", mins="11 min", secs=645),
        themes=[
            ("Foundations", "When did you last ask for what you want, starting with \"I\"?", [
                "What Being a Reconnected Woman Means, and the Standards",
                "Reflections, Receiving and the Five-Minute Shares",
                "Self-Acknowledgement, Surrender and Saying No",
                "The Pilot Close, the Hut and the Three-Part Frame"]),
            ("Self-Recognition", "Who are you intentionally becoming?", [
                "Who You're Becoming, and Self-Recognition for Unconditional Worth",
                "The Witness Session: Acknowledgements and Six Minutes Each",
                "The First Hot Seats: Deservingness and the Raised Voice"]),
            ("Personal Responsibility", "What are you responsible for that isn't yours?", [
                "Loop Closure, New Women, and Personal Responsibility Launched",
                "Responsible for the Response, Not the Outcome",
                "Five-Minute Shares: Self-Esteem, Unbothered, and the Robotics of Life",
                "Hot Seats: The Cycle, the Giver, and Unexpressed Expectations"]),
            ("Personal Needs", "What have you been telling yourself you're fine without?", [
                "Open Session: What I've Been Telling Myself I'm Fine Without",
                "Where Needs Go: Strategies, Mirroring and the Three Steps"]),
        ],
        close="If it resonates, come and join us at the next open session.",
    ),
]

CSS = r"""
:root{--navy:#04122A;--black:#061938;--card:#0A1D3C;--border:#1B2C46;--cream:#F1ECE1;
 --coral:#FF501F;--coral-lift:#FF6A3D;--gold:#E8C65F;--mist:#B1BFD7;--slate:#8794AD;
 --head:'Poppins',system-ui,-apple-system,sans-serif;--body:'Montserrat',system-ui,-apple-system,sans-serif;
 --gut:clamp(20px,5vw,52px)}
*{box-sizing:border-box}
html,body{margin:0;background:var(--navy);color:var(--mist)}
body{font:400 16px/1.6 var(--body);-webkit-font-smoothing:antialiased}
h1,h2,h3{font-family:var(--head);margin:0;color:var(--cream);text-wrap:balance}
a{color:var(--cream)}
.in{max-width:1120px;margin:0 auto;padding:0 var(--gut)}
.ey{font:800 .68rem/1 var(--head);letter-spacing:.22em;text-transform:uppercase;color:var(--gold);margin:0 0 12px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:10px;min-height:54px;font:700 .8rem/1 var(--head);
 letter-spacing:.12em;text-transform:uppercase;text-decoration:none;background:var(--coral);color:#fff;padding:0 28px;border-radius:4px}
.btn:hover,.btn:focus-visible{background:var(--coral-lift)}

/* hero: headline, line, card | form */
#hero{padding:104px 0 40px;background:radial-gradient(120% 80% at 20% 0%,#0A2148 0%,#061938 50%,#04122A 100%)}
#hero .grid{display:grid;grid-template-columns:1fr;gap:28px}
h1{font-size:clamp(34px,9vw,60px);font-weight:700;line-height:1.04;letter-spacing:-.03em}
h1 b{color:var(--gold);font-weight:700}
.line{font-size:1.05rem;margin:12px 0 0;color:var(--mist);max-width:34ch}

/* the episode card */
.ep{margin-top:24px;display:flex;gap:16px;align-items:center;background:var(--card);border:1px solid var(--border);
 border-radius:14px;padding:14px;max-width:520px}
.cover{flex:none;width:96px;height:96px;border-radius:10px;position:relative;overflow:hidden;
 background:linear-gradient(150deg,#0D2A5C 0%,#061938 70%);border:1px solid #23395E}
.cover span{position:absolute;left:8px;right:4px;bottom:8px;font:700 .7rem/1.08 var(--head);color:var(--cream);letter-spacing:-.01em}
.cover span b{display:block;color:var(--gold)}
.cover i{position:absolute;top:8px;left:9px;font:800 .5rem/1 var(--head);letter-spacing:.18em;color:var(--gold);font-style:normal}
.ep .tx{flex:1;min-width:0}
.ep .k{font:800 .62rem/1 var(--head);letter-spacing:.2em;text-transform:uppercase;color:var(--gold);margin:0 0 6px}
.ep .t{font:600 1.02rem/1.3 var(--head);color:var(--cream);margin:0}
.ep .m{font-size:.82rem;color:var(--slate);margin:4px 0 0}
.ep .bar{height:4px;background:#1E3354;border-radius:2px;margin-top:8px;overflow:hidden}
.ep .bar i{display:block;height:100%;width:0;background:var(--gold)}
.play{flex:none;width:64px;height:64px;border-radius:50%;border:0;background:var(--coral);color:#fff;cursor:pointer;
 display:grid;place-items:center;box-shadow:0 6px 20px rgba(255,80,31,.35)}
.play:hover,.play:focus-visible{background:var(--coral-lift)}
.play:focus-visible{outline:2px solid var(--gold);outline-offset:3px}
.play svg{width:24px;height:24px;fill:#fff}
.play .pa{display:none}.play.on .pa{display:block}.play.on .pl{display:none}

/* form */
.formbox{background:var(--black);border:1px solid var(--border);border-top:3px solid var(--gold);border-radius:14px;padding:24px 20px}
.formbox h2{font-size:1.4rem;font-weight:700;margin:0 0 16px}

/* themes */
#themes{padding:56px 0 24px}
#themes h2,#about h2{font-size:clamp(24px,6vw,34px);font-weight:700;letter-spacing:-.02em}
.tiles{display:grid;grid-template-columns:1fr;gap:12px;margin:22px 0 0;padding:0;list-style:none}
.tiles details{background:var(--card);border:1px solid var(--border);border-radius:12px}
.tiles summary{list-style:none;cursor:pointer;padding:18px 52px 18px 18px;position:relative;min-height:64px}
.tiles summary::-webkit-details-marker{display:none}
.tiles summary::after{content:"+";position:absolute;right:18px;top:50%;transform:translateY(-50%);
 width:28px;height:28px;border-radius:50%;border:1px solid #2C4369;color:var(--gold);display:grid;place-items:center;font:600 18px/1 var(--head)}
.tiles details[open] summary::after{content:"\2212"}
.tiles h3{font-size:1rem;font-weight:700}
.tiles p{margin:4px 0 0;font-size:.92rem;color:var(--mist)}
.tiles ol{margin:0;padding:0 18px 16px 38px;font-size:.88rem;color:var(--cream)}
.tiles ol li{padding:3px 0}
.tiles .n{display:inline-block;margin-top:8px;font:700 .64rem/1 var(--head);letter-spacing:.16em;text-transform:uppercase;color:var(--slate)}

/* about + close */
#about{padding:40px 0 64px}
#about p{max-width:58ch;margin:14px 0 26px}
#about .btn{margin-top:4px}

@media(min-width:900px){
 #hero{padding:150px 0 72px}
 #hero .grid{grid-template-columns:1.05fr .95fr;gap:64px;align-items:stretch}
 #hero .lc{display:flex;flex-direction:column}
 #hero .lc .ep{margin-top:auto}
 #hero .lc .line{margin-bottom:28px}
 .formbox{border-top-width:1px;border-top-color:var(--border);box-shadow:inset 0 3px 0 var(--gold)}
 .tiles{grid-template-columns:repeat(2,1fr)}
 .formbox{padding:32px}
}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
"""

JS = r"""
(function(){
  var a=document.getElementById('as-audio'), b=document.getElementById('as-play'), bar=document.getElementById('as-bar'), m=document.getElementById('as-meta'), base=m.textContent;
  function fmt(s){s=Math.floor(s||0);return Math.floor(s/60)+':'+String(s%60).padStart(2,'0');}
  b.addEventListener('click',function(){ if(a.paused){a.play();}else{a.pause();} });
  a.addEventListener('play',function(){b.classList.add('on');b.setAttribute('aria-label','Pause the sample episode');
    try{ if(window.gtag) gtag('event','audio_play',{page:location.pathname}); }catch(e){} });
  a.addEventListener('pause',function(){b.classList.remove('on');b.setAttribute('aria-label','Play the sample episode');});
  a.addEventListener('timeupdate',function(){ if(a.duration){bar.style.width=(a.currentTime/a.duration*100)+'%'; m.textContent=fmt(a.currentTime)+' / '+fmt(a.duration);} });
  a.addEventListener('ended',function(){m.textContent=base;});
})();
"""

PLAY = ('<svg class="pl" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15l13-7.5z"/></svg>'
        '<svg class="pa" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg>')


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
         "about": [{"@type": "Thing", "name": t} for t, _, _ in p["themes"]],
         "subjectOf": {"@id": origin + p["programme"] + "/#webpage"},
         "associatedMedia": {
             "@type": "AudioObject", "@id": canonical + "#sample-episode",
             "name": p["sample"]["title"],
             "duration": "PT%dM%dS" % divmod(p["sample"]["secs"], 60),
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
        total = sum(len(x) for _, _, x in p["themes"])
        tiles = "".join(
            f'<li><details><summary><h3>{e(t)}</h3><p>{e(line)}</p>'
            f'<span class="n">{len(eps)} episode{"s" if len(eps) > 1 else ""}</span></summary>'
            '<ol>' + "".join(f"<li>{e(x)}</li>" for x in eps) + '</ol></details></li>'
            for t, line, eps in p["themes"])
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
<section id="hero"><div class="in"><p class="ey">Free audio series</p></div><div class="in grid">
  <div class="lc">
    <h1>The <b>Reconnected</b> {e(p['word'])} audio series</h1>
    <p class="line">{e(p['line'])}</p>
    <div class="ep">
      <div class="cover" aria-hidden="true"><i>AUDIO</i><span>The <b>Reconnected</b>{e(p['word'])}</span></div>
      <div class="tx">
        <p class="k">Listen now</p>
        <p class="t">{e(p['sample']['title'])}</p>
        <p class="m" id="as-meta">Sample episode · {e(p['sample']['mins'])}</p>
        <div class="bar"><i id="as-bar"></i></div>
      </div>
      <button class="play" id="as-play" type="button" aria-label="Play the sample episode">{PLAY}</button>
      <audio id="as-audio" preload="none" src="{p['sample']['file']}"></audio>
    </div>
  </div>
  <div class="formbox" id="get-the-series">
    <h2>Get the full series free</h2>
    {form}
  </div>
</div></section>
<section id="themes"><div class="in">
  <p class="ey">{total} episodes and growing</p>
  <h2>What the episodes cover</h2>
  <ul class="tiles">{tiles}</ul>
</div></section>
<section id="about"><div class="in">
  <p>{e(p['about'])}</p>
  <p>{e(p['close'])} <a href="{p['programme']}/">Check it out</a>.</p>
  <a class="btn" href="#get-the-series">Send me the series</a>
</div></section>
</main>
<parallaxx-footer></parallaxx-footer>
<script src="/parallaxx-nav.js"></script>
<script src="/parallaxx-footer.js"></script>
<script>{JS}</script>
{ctx['analytics_body']}
</body>
</html>
"""
        out = dist / p["path"].strip("/") / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page, encoding="utf-8")
        urls.append(p["path"] + "/")
    return urls
