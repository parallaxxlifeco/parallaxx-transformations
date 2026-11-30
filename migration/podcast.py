"""
podcast.py -- the Reconnect You page, /reconnect-you-podcast-with-daniel-lawson/.

Built 30 Nov 2026. The old Wix page at this address was a banner and a YouTube
button, and since the migration the address had been a 301 to the channel. It
is now a native, indexed page: a hand-picked set of episodes, grouped by the
three kinds of video on the channel, each playing on the page from YouTube.

HOW IT PLAYS. Nothing reaches YouTube until someone presses play. Each card is
a button with a thumbnail; on click the page opens a player window and builds a
youtube-nocookie iframe. Same click-to-load rule as the journal VSL.

THUMBNAILS are fetched from YouTube at BUILD time and served from /assets/img/
(yt-<id>.jpg), so a visit never calls YouTube for them either. If the fetch
fails (no network on the build machine), the card falls back to YouTube's own
image URL and the build says so.

TO CHANGE THE EPISODES: edit EPISODES below. id = the YouTube video id, kind =
"talk" (conversation with a guest) | "teach" (one idea) | "story" (his own
story). Titles are the YouTube titles. FEATURED is the big one at the top.
"""

import html
import json
import pathlib
import urllib.error
import urllib.request

PATH = "/reconnect-you-podcast-with-daniel-lawson"
CHANNEL = "https://www.youtube.com/@ReconnectYou1"

# (key, row title, one-line description, end-of-row card label)
KINDS = [
    ("talk",  "Conversations", "Long conversations with people who lost their way and rebuilt their life, and how they did it.", "More conversations on YouTube"),
    ("teach", "Teachings",     "Shorter episodes on one idea at a time: relationships, success, and feeling again.", "More teachings on YouTube"),
    ("story", "My story",      "The years I got wrong, the woman I almost ignored, and what changed.", "More of my story on YouTube"),
]

FEATURED = "1Dn8Cf5bRYo"

# (id, kind, title, duration) -- order is the order within each row; strongest first.
EPISODES = [
    ("1Dn8Cf5bRYo", "story", "I Sold My Soul for Success... Then Walked Away | My True Story", "46:01"),
    ("qePTGj1Vjaw", "story", "We Broke Every Rule of Dating and Somehow It Worked [Our Real Story]", "1:26:16"),
    ("h109TBR_26I", "talk",  "Why Men Need Permission to Approach Women | Tristan Yoder", "1:17:35"),
    ("z7Udlcg1eB8", "teach", "The REAL Reason Talking It Out Fails in Relationships", "15:55"),
    ("5DcethptE88", "talk",  "Healing the Father Wound: Fear, Masculinity & the Conversation Most Men Avoid | Alex Lehmann", "1:13:41"),
    ("L6UciqWU5eI", "story", "How We Built Bali’s #1 Networking Event: The GIVE IT ALL Story", "1:08:33"),
    ("oXyBIIEVtuc", "talk",  "The Truth About Self-Sabotage Nobody Wants to Hear | Fil Biggs", "1:03:27"),
    ("7Kav_h-lFFA", "teach", "Why Your Success Isn't Filling the Void", "9:09"),
    ("aiiDVN-CQZQ", "talk",  "He Did Everything Right… But It Still Wasn’t Enough | Alex Shaw", "1:08:57"),
    ("KiuINDez4Rw", "story", "I Almost Ignored the Woman Who Changed My Life", "6:36"),
    ("Im7G0yUxGnQ", "talk",  "Why I Choose Suffering On Purpose | François de Neuville (Former Commando)", "1:17:55"),
    ("Th8vouSulxs", "teach", "The #1 Relationship Question You MUST Ask (Before It's Too Late)", "14:02"),
    ("6p-ximVEwiI", "talk",  "My Business Partner Destroyed My Company While I Was in Rehab | Chris Howard", "1:08:06"),
    ("tutaCGcnP84", "teach", "Why You Struggle With Emotional Numbness and How to Feel Fully Again", "20:50"),
    ("u3VATpJ2HEA", "story", "Fear of Love: How I Sabotaged Every Relationship (Until This Lesson)", "5:36"),
    ("195srFNpNYU", "teach", "Breaking Free: How to Escape Life's Constraints", "13:52"),
    ("LGfUw0WrtKc", "teach", "Don't Fall for the Work-Life Balance Lie", "11:22"),
]

TITLE = "Reconnect You Podcast with Daniel Lawson"
DESC = ("Reconnect You with Daniel Lawson: conversations, teachings and his own story on "
        "relationships, success and feeling again. Watch the best episodes here.")
LEDE = ("Helping you improve your relationships with your partner, your kids, your friends "
        "through taking care of what matters most, you.")

CSS = r"""
:root{--navy:#04122A;--black:#061938;--ink:#030C1C;--card:#0A1D3C;--border:#1B2C46;
 --cream:#F1ECE1;--cream2:#F7F3EA;--line:#DED6C4;--coral:#FF501F;--coral-lift:#FF6A3D;
 --gold:#E8C65F;--bronze:#A08A5E;--mist:#B1BFD7;--slate:#7C89A3;--inkt:#1F2A3D;--inks:#5A6274;
 --head:'Poppins',system-ui,-apple-system,sans-serif;--body:'Montserrat',system-ui,-apple-system,sans-serif;
 --gut:clamp(16px,4vw,52px)}
*{box-sizing:border-box}
html,body{margin:0;background:var(--navy);color:var(--mist)}
body{font:400 16px/1.65 var(--body);-webkit-font-smoothing:antialiased}
.pc-sec{padding:clamp(52px,6.5vw,92px) var(--gut)}
.pc-in{max-width:1180px;margin:0 auto}
.ey{font:800 .66rem/1 var(--head);letter-spacing:.24em;text-transform:uppercase;color:var(--gold);margin:0 0 14px}
h1,h2,h3{font-family:var(--head);margin:0;color:var(--cream);text-wrap:balance}
.btn{display:inline-flex;align-items:center;gap:10px;font:700 .76rem/1 var(--head);letter-spacing:.13em;
 text-transform:uppercase;text-decoration:none;background:var(--coral);color:#fff;padding:16px 26px;border-radius:2px;
 border:0;cursor:pointer;transition:background .2s,transform .2s}
.btn:hover,.btn:focus-visible{background:var(--coral-lift);transform:translateY(-2px)}
.btn:focus-visible,.ep:focus-visible,.track:focus-visible,.card.more:focus-visible{outline:2px solid var(--gold);outline-offset:3px}
.lnk{color:var(--cream);font-weight:600;font-size:.9rem;text-decoration:none;border-bottom:1px solid rgba(232,198,95,.5);padding-bottom:2px}
.lnk:hover{color:var(--gold)}

/* hero */
#pc-hero{padding-top:clamp(110px,12vw,150px);
 background:radial-gradient(120% 90% at 30% 10%,#0A2148 0%,#061938 46%,#030C1E 100%)}
#pc-hero .grid{display:grid;grid-template-columns:.9fr 1.1fr;gap:clamp(28px,4vw,60px);align-items:center}
#pc-hero h1{font-size:clamp(40px,6vw,72px);font-weight:700;line-height:1;letter-spacing:-.03em}
#pc-hero h1 span{display:block;font-size:.42em;font-weight:500;letter-spacing:0;color:var(--gold);margin-top:12px}
#pc-hero .lede{font-size:clamp(16px,1.5vw,18px);line-height:1.6;margin:22px 0 28px;max-width:44ch}
#pc-hero .acts{display:flex;flex-wrap:wrap;align-items:center;gap:22px}
.feat .cap{margin:12px 0 0;font-size:.85rem;color:var(--slate)}
.feat .cap b{display:block;color:var(--cream);font:600 1rem/1.35 var(--head);margin-bottom:3px}
@media(max-width:900px){#pc-hero .grid{grid-template-columns:1fr}}

/* thumbnails as play buttons */
.ep{display:block;width:100%;padding:0;border:0;background:#000;cursor:pointer;position:relative;
 aspect-ratio:16/9;overflow:hidden;border-radius:4px}
.ep img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .5s,filter .3s;filter:brightness(.92)}
.ep:hover img{transform:scale(1.03);filter:brightness(1)}
.ep .pl{position:absolute;left:12px;bottom:12px;width:46px;height:46px;border-radius:50%;
 background:var(--coral);box-shadow:0 8px 24px rgba(0,0,0,.45);transition:transform .25s}
.ep .pl:after{content:'';position:absolute;top:50%;left:54%;transform:translate(-50%,-50%);
 border-style:solid;border-width:8px 0 8px 13px;border-color:transparent transparent transparent #fff}
.ep:hover .pl{transform:scale(1.08)}
.ep .du{position:absolute;right:8px;bottom:8px;background:rgba(3,12,28,.85);color:#fff;
 font:600 .72rem/1 var(--body);padding:5px 7px;border-radius:3px}
.feat .ep .pl{width:64px;height:64px;left:18px;bottom:18px}
.feat .ep .pl:after{border-width:11px 0 11px 18px}

/* one row per kind of episode, sliding sideways */
#pc-eps{background:var(--black)}
.row + .row{margin-top:clamp(40px,5vw,64px)}
.rhead{display:flex;justify-content:space-between;align-items:flex-end;gap:20px;margin-bottom:16px}
.rhead h2{font-size:clamp(22px,2.4vw,30px);font-weight:700;letter-spacing:-.01em}
.rhead p{margin:6px 0 0;font-size:.92rem;max-width:60ch}
.arrows{display:flex;gap:8px;flex:none}
.arr{width:42px;height:42px;border-radius:50%;border:1px solid var(--border);background:var(--card);color:var(--cream);
 font-size:18px;cursor:pointer;transition:border-color .2s,opacity .2s}
.arr:hover{border-color:var(--gold)}
.arr:disabled{opacity:.3;cursor:default}
.track{display:flex;gap:clamp(14px,1.6vw,22px);overflow-x:auto;scroll-snap-type:x mandatory;scroll-behavior:smooth;
 padding-bottom:6px;scrollbar-width:none;-webkit-overflow-scrolling:touch}
.track::-webkit-scrollbar{display:none}
.card{flex:0 0 calc((100% - 3 * clamp(14px,1.6vw,22px)) / 3.35);scroll-snap-align:start;min-width:0}
.card h3{font:600 .95rem/1.35 var(--head);margin:12px 0 0}
.card.more{display:flex;text-decoration:none}
.mbox{display:flex;flex-direction:column;justify-content:center;align-items:flex-start;gap:12px;width:100%;
 aspect-ratio:16/9;border:1px solid var(--border);border-radius:4px;background:var(--card);padding:20px;
 font:600 1rem/1.35 var(--head);color:var(--cream);transition:border-color .2s}
.mbox i{font-style:normal;width:40px;height:40px;border-radius:50%;background:var(--coral);color:#fff;
 display:flex;align-items:center;justify-content:center;font-size:18px}
.card.more:hover .mbox{border-color:var(--gold)}
@media(max-width:1000px){.card{flex-basis:calc((100% - 2 * 16px) / 2.3)}}
@media(max-width:600px){
 .card{flex-basis:78%}
 .arrows{display:none}
 .rhead p{font-size:.86rem}
}
/* close */
#pc-more{background:var(--cream);color:var(--inks);text-align:center}
#pc-more h2{color:var(--inkt);font-size:clamp(24px,3vw,36px);font-weight:700;letter-spacing:-.02em;margin-bottom:12px}
#pc-more p{max-width:52ch;margin:0 auto 26px}

/* the player window */
#pc-player{position:fixed;inset:0;z-index:300;background:rgba(3,12,28,.94);display:flex;align-items:center;justify-content:center;padding:16px}
#pc-player[hidden]{display:none}
#pc-player .box{width:min(1100px,100%)}
#pc-player .frame{position:relative;aspect-ratio:16/9;background:#000;border-radius:4px;overflow:hidden}
#pc-player iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
#pc-player .ttl{margin:12px 44px 0 0;color:var(--cream);font:600 .98rem/1.4 var(--head)}
#pc-player .x{position:absolute;top:12px;right:14px;width:44px;height:44px;border-radius:50%;border:0;
 background:var(--coral);color:#fff;font-size:26px;line-height:44px;cursor:pointer}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
"""

JS = r"""
(function(){
  var pl=document.getElementById('pc-player'), fr=pl.querySelector('.frame'), tt=pl.querySelector('.ttl'), last;
  function open(id,title){
    last=document.activeElement;
    fr.innerHTML='<iframe src="https://www.youtube-nocookie.com/embed/'+id+'?autoplay=1&rel=0&modestbranding=1&playsinline=1" title="'+title.replace(/"/g,'&quot;')+'" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe>';
    tt.textContent=title; pl.hidden=false; document.documentElement.style.overflow='hidden';
    pl.querySelector('.x').focus();
    try{ if(window.gtag) gtag('event','video_open',{video_id:id}); }catch(e){}
  }
  function close(){ fr.innerHTML=''; pl.hidden=true; document.documentElement.style.overflow=''; if(last) try{last.focus();}catch(e){} }
  [].slice.call(document.querySelectorAll('.ep[data-yt]')).forEach(function(b){
    b.addEventListener('click',function(){ open(b.getAttribute('data-yt'), b.getAttribute('data-title')); });
  });
  pl.querySelector('.x').addEventListener('click',close);
  pl.addEventListener('click',function(e){ if(e.target===pl) close(); });
  document.addEventListener('keydown',function(e){ if(e.key==='Escape'&&!pl.hidden) close(); });
  [].slice.call(document.querySelectorAll('.row')).forEach(function(r){
    var t=r.querySelector('.track'), pv=r.querySelector('.prev'), nx=r.querySelector('.next');
    function step(){ var c=t.querySelector('.card'); return c ? (c.getBoundingClientRect().width + 20) * 2 : t.clientWidth * .8; }
    function sync(){ pv.disabled = t.scrollLeft < 4; nx.disabled = t.scrollLeft + t.clientWidth > t.scrollWidth - 4; }
    pv.addEventListener('click', function(){ t.scrollBy({left:-step(), behavior:'smooth'}); });
    nx.addEventListener('click', function(){ t.scrollBy({left:step(), behavior:'smooth'}); });
    t.addEventListener('scroll', sync, {passive:true}); window.addEventListener('resize', sync); sync();
  });
})();
"""


def _thumbs(dist):
    """Fetch each thumbnail once into dist/assets/img. Returns {id: url}."""
    out, failed = {}, 0
    d = dist / "assets" / "img"
    d.mkdir(parents=True, exist_ok=True)
    offline = False  # one network failure means no network: stop trying, don't stall the build
    for vid, *_ in EPISODES:
        f = d / f"yt-{vid}.jpg"
        if not f.exists() and not offline:
            for size in ("maxresdefault", "hqdefault"):
                try:
                    with urllib.request.urlopen(f"https://i.ytimg.com/vi/{vid}/{size}.jpg", timeout=6) as r:
                        data = r.read()
                    if len(data) > 2000:
                        f.write_bytes(data); break
                except urllib.error.HTTPError:
                    continue          # this size doesn't exist for this video
                except Exception:
                    offline = True; break
        if f.exists():
            out[vid] = f"/assets/img/yt-{vid}.jpg"
        else:
            out[vid] = f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"; failed += 1
    return out, failed


def build(ctx, dist):
    e = lambda s: html.escape(s, quote=True)
    thumbs, failed = _thumbs(dist)
    by = {v[0]: v for v in EPISODES}

    def ep_button(vid, title, dur, eager=False):
        lazy = '' if eager else 'loading="lazy" '
        return (f'<button class="ep" type="button" data-yt="{vid}" data-title="{e(title)}" '
                f'aria-label="Play: {e(title)}"><img src="{thumbs[vid]}" alt="" width="1280" height="720" '
                f'{lazy}decoding="async"><span class="pl" aria-hidden="true"></span>'
                f'<span class="du">{dur}</span></button>')

    f = by[FEATURED]
    # The featured episode sits in the hero, so it is left out of the rows below.
    grid = [x for x in EPISODES if x[0] != FEATURED]
    rows = ""
    for k, name, d, more in KINDS:
        eps = [x for x in grid if x[1] == k]
        cards = "".join(
            f'<article class="card">{ep_button(v, t, du)}<h3>{e(t)}</h3></article>' for v, _, t, du in eps)
        cards += (f'<a class="card more" href="{CHANNEL}/videos" target="_blank" rel="noopener">'
                  f'<span class="mbox"><span>{e(more)}</span><i aria-hidden="true">&rarr;</i></span></a>')
        rows += (f'<div class="row" data-k="{k}"><div class="rhead"><div><h2>{name}</h2><p>{e(d)}</p></div>'
                 f'<div class="arrows"><button type="button" class="arr prev" aria-label="Scroll {name} back">&larr;</button>'
                 f'<button type="button" class="arr next" aria-label="Scroll {name} forward">&rarr;</button></div></div>'
                 f'<div class="track" tabindex="0" aria-label="{name}">{cards}</div></div>')

    canonical = ctx["origin"] + PATH + "/"
    graph = [{
        "@type": "CollectionPage", "@id": canonical + "#webpage", "url": canonical,
        "name": TITLE, "description": DESC, "isPartOf": {"@id": ctx["org_id"]},
        "about": {"@id": ctx["person_id"]},
        "mainEntity": {"@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "url": f"https://www.youtube.com/watch?v={v}", "name": t}
            for i, (v, k, t, du) in enumerate(EPISODES)]},
    }]
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(TITLE)} | Parallaxx Transformations</title>
<meta name="description" content="{e(DESC)}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Parallaxx Transformations">
<meta property="og:url" content="{canonical}">
<meta property="og:title" content="{e(TITLE)}">
<meta property="og:description" content="{e(DESC)}">
<meta property="og:image" content="{ctx['origin'] + thumbs[FEATURED] if thumbs[FEATURED].startswith('/') else thumbs[FEATURED]}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.png">
<meta name="theme-color" content="#061938">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700;800&family=Poppins:wght@500;600;700&display=swap" rel="stylesheet">
<style>{CSS}</style>
{ctx['dump_schema'](graph)}
{ctx['analytics_head']}
</head>
<body>
<parallaxx-nav></parallaxx-nav>
<main>
<section class="pc-sec" id="pc-hero"><div class="pc-in grid">
  <div>
    <p class="ey">The podcast</p>
    <h1>Reconnect You<span>with Daniel Lawson</span></h1>
    <p class="lede">{e(LEDE)}</p>
    <div class="acts"><a class="btn" href="{CHANNEL}?sub_confirmation=1" target="_blank" rel="noopener">Subscribe on YouTube</a>
      <a class="lnk" href="#pc-eps">Browse the episodes</a></div>
  </div>
  <div class="feat">{ep_button(f[0], f[2], f[3], eager=True)}
    <p class="cap"><b>{e(f[2])}</b>Start here. The story behind everything else on the channel.</p></div>
</div></section>
<section class="pc-sec" id="pc-eps"><div class="pc-in">
  {rows}
</div></section>
<section class="pc-sec" id="pc-more"><div class="pc-in">
  <h2>There are over 80 episodes on the channel.</h2>
  <p>New conversations, teachings and stories go up there first. If this resonates, check it out and subscribe.</p>
  <a class="btn" href="{CHANNEL}/videos" target="_blank" rel="noopener">See every episode on YouTube</a>
</div></section>
</main>
<div id="pc-player" hidden role="dialog" aria-modal="true" aria-label="Video player">
  <button class="x" type="button" aria-label="Close">&times;</button>
  <div class="box"><div class="frame"></div><p class="ttl"></p></div>
</div>
<parallaxx-footer></parallaxx-footer>
<script src="/parallaxx-nav.js"></script>
<script src="/parallaxx-footer.js"></script>
<script>{JS}</script>
{ctx['analytics_body']}
</body>
</html>
"""
    out = dist / PATH.strip("/") / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    return PATH + "/", failed
