"""
video_page.py -- the page the LinkedIn video openers send people to (15 Dec 2026).

    /video/?v=MA   /video/?v=MB   (men: Daniel's account, A and B openers)
    /video/?v=WA   /video/?v=WB   (women: Daniel's account)
    /video/?v=LMA  /video/?v=LWA  (Luiza's account)

One job: watch the video, then register for the free open session. The version
in the link decides which door the page is for (M = The Reconnected Man,
W = The Reconnected Woman) and rides on to the register button as utm tags:

    utm_source=linkedin  utm_medium=dm  utm_campaign=video-opener  utm_content=<v>

The circle page's form (app.parallaxxtransformations.com/forms/embed.js) reads
those from its address, so every registration in the engine carries the opener
version it came from. That is what the opener test is judged on
(LinkedIn/Strategy/Video openers - LOCKED (15 Dec 2026).md in the Avatar folder).

With no v, or one it doesn't know, the page shows both doors. A source that isn't an
opener (?v=SITE homepage pop-out, ?v=LI LinkedIn Featured, ?v=IG bio, ?v=YT) shows both
doors and both carry it as utm_content. &embed=1 (the homepage pop-out) opens every link
in the full window.

TO PUT THE VIDEO IN: set YOUTUBE_ID below to the video's id (the part after
watch?v= in its YouTube address), push, done. Until then the frame shows
PLACEHOLDER. Plays of an embedded YouTube video count as views on YouTube.

Wording: the headings are the openers' own topic lines, so the page answers the
message that sent them here. Daniel's words; change them here only.
"""

YOUTUBE_ID = "q3Vfat_Q42M"  # https://youtu.be/q3Vfat_Q42M (15 Dec 2026). Empty shows the placeholder

# THE TRAILER FIRST (Daniel, 23 Dec 2026). GA4 16-22 Dec: 6 in 10 visitors left without
# pressing play on the 15-minute video. So the page opens on the 60 s vertical trailer
# (the Instagram story cut, "TRAILER - Story 60s preview"), hosted on the site so it
# starts at once: muted autoplay with its burned-in captions, a "Tap for sound" button,
# then "Watch the full video (15 min)" swaps in the YouTube player and starts it.
# Empty TRAILER_SRC = the old page (YouTube player only).
TRAILER_SRC = "/media/video-trailer.mp4"            # vertical 9:16, shown on phones (portrait screens)
TRAILER_POSTER = "/media/video-trailer-poster.jpg"
# Landscape 16:9 cut, shown on wider screens (desktop, tablets held sideways).
# Empty = the vertical cut everywhere. Drop the file in media/ and set both names.
TRAILER_WIDE_SRC = "/media/video-trailer-wide.mp4"
TRAILER_WIDE_POSTER = "/media/video-trailer-wide-poster.jpg"
FULL_LABEL = "Watch the full video (15 min)"

PLACEHOLDER = "The video is in the edit and will be here very soon."

# THE BUTTON WAITS FOR THE INVITATION (Daniel, 15 Dec 2026). The register button
# stays hidden until the video reaches REVEAL_AT seconds: the moment Daniel says
# "So once a month I run a free live session". A browser that has reached it once
# keeps the button (localStorage px-video-reveal), so nobody re-watches to register.
# PLACEHOLDER VALUE until the edit is uploaded: set it to the exact second then.
REVEAL_AT = 0  # exact second of the invitation; 0 = use REVEAL_FRACTION instead
# Until the exact second is set: the invitation starts 94% of the way through the
# script's words, so the button shows at 92% of the video's length (a little early
# rather than late). Setting REVEAL_AT to a second overrides this.
REVEAL_FRACTION = 0.92
WAIT_NOTE = "Your invitation to the live session is at the end."
# SHOW THE BUTTON FROM THE START (Daniel, 23 Dec 2026). GA4 16-22 Dec: 42 people on the
# page, 16 pressed play, 2 reached the 92% reveal. So the register button sits under
# the video from the start, for anyone who won't watch. The 92% point still sends
# video_reveal, so how many reach the invitation is still measured.
# Set to False to go back to hiding it until the invitation.
SHOW_FROM_START = True

# How far people watch, per opener version: GA4 event video_progress
# {version, percent} at 25, 50, 75 and 90 per cent, and video_reveal when the
# button appears. Read them in GA4 by the version (v) they carry.


DOORS = {
    "M": dict(
        heading="Why so many of us feel selfish doing anything just for ourselves",
        page="/the-reconnected-man/",
        button="Register For The Open Session",
        note="Free and online. The Reconnected Man.",
    ),
    "W": dict(
        heading="Why it can feel easier to do it all on your own than to ask for help",
        page="/the-reconnected-woman/",
        button="Register For The Open Session",
        note="Free and online. The Reconnected Woman.",
    ),
}
BOTH_HEADING = "Why we stop asking for what we want"

UTM = "utm_source=linkedin&utm_medium=dm&utm_campaign=video-opener&utm_content="


def check(live: bool) -> list:
    # An empty YOUTUBE_ID is allowed on the live site on purpose (Daniel, 15 Dec
    # 2026: placeholder until the edit is done). Nothing else to check.
    return []


CSS = """
.vp{width:100%;max-width:820px;text-align:center}
.vp h1{margin:0 0 26px;font:500 clamp(1.55rem,4.2vw,2.4rem)/1.22 'Poppins',system-ui,sans-serif;
 letter-spacing:-.01em;color:var(--cream);text-wrap:balance}
.vp .sub{margin:0 auto 26px;max-width:46ch;color:var(--mist);font-size:1.02rem}
.vp .vid iframe{display:block;width:100%;height:100%;border:0}
.vp .ph{display:flex;align-items:center;justify-content:center;height:100%;padding:24px;
 color:var(--mist);font-size:1rem;background:radial-gradient(ellipse at 50% 40%,#0F2448 0%,#04122A 70%)}
.vp .trailer{position:relative;margin:0 auto;width:min(100%,calc(72vh*9/16));aspect-ratio:9/16;
 border-radius:16px;overflow:hidden;border:1px solid var(--border);background:#000;box-shadow:0 24px 60px rgba(0,0,0,.45)}
.vp .trailer video{display:block;width:100%;height:100%;object-fit:cover}
.vp .trailer.wide{width:100%;aspect-ratio:16/9}
.vp .snd{position:absolute;right:12px;top:12px;border:0;border-radius:999px;padding:9px 14px;
 background:rgba(4,18,42,.72);color:#fff;font:600 .85rem/1 'Poppins',system-ui,sans-serif;cursor:pointer}
.vp .full-go{margin:22px 0 0;display:inline-block;color:var(--cream);background:none;cursor:pointer;
 font:600 1rem/1.2 'Poppins',system-ui,sans-serif;padding:10px 4px;border:0;border-bottom:1px solid rgba(232,198,95,.6)}
.vp .full-go:hover,.vp .full-go:focus-visible{color:var(--gold)}
.vp.has-trailer .vid{display:none}
.vp.has-trailer.full .vid{display:block}
.vp.has-trailer.full .trailer,.vp.has-trailer.full .full-go{display:none}
.vp .note{margin:2px 0 0;color:var(--slate);font-size:.9rem}
.vp .wait{margin:22px 0 0;color:var(--slate);font-size:.92rem}
.vp.locked .cta{display:none}
.vp:not(.locked) .wait{display:none}
.vp .cta{animation:vpin .6s ease both}
@keyframes vpin{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
html.vp-embed #px-consent{display:none!important}
html.vp-embed main{padding:28px 16px 32px;align-items:flex-start;background:var(--deep)}
.vp .both{display:none;flex-wrap:wrap;justify-content:center;gap:12px}
.vp[data-door=""] .both{display:flex}
.vp[data-door=""] .one{display:none}
"""


def _frame(e) -> str:
    if YOUTUBE_ID:
        src = f"https://www.youtube-nocookie.com/embed/{YOUTUBE_ID}?rel=0&modestbranding=1&playsinline=1&enablejsapi=1"
        return (f'<iframe id="px-yt" src="{e(src)}" title="Video" '
                'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; '
                'picture-in-picture; web-share" allowfullscreen></iframe>')
    return f'<div class="ph">{e(PLACEHOLDER)}</div>'


def inner(e) -> str:
    m, w = DOORS["M"], DOORS["W"]
    locked = "" if SHOW_FROM_START else " locked"
    tr = ""
    if TRAILER_SRC and YOUTUBE_ID:
        locked += " has-trailer"
        # The video's src is set by the script for the screen it lands on (no src here, so
        # a phone never downloads the landscape file, or the other way round).
        tr = (f'<div class="trailer" data-tall="{e(TRAILER_SRC)}" data-tall-poster="{e(TRAILER_POSTER)}" '
              f'data-wide="{e(TRAILER_WIDE_SRC)}" data-wide-poster="{e(TRAILER_WIDE_POSTER)}">'
              '<video id="px-tr" muted autoplay playsinline preload="auto"></video>'
              '<button type="button" class="snd" id="px-snd">Tap for sound</button></div>\n'
              f'    <button type="button" class="full-go" id="px-full">{e(FULL_LABEL)} <span aria-hidden="true">&rarr;</span></button>\n    ')
    return f"""  <div class="vp{locked}" data-door="">
    <h1 class="js-h" data-m="{e(m['heading'])}" data-w="{e(w['heading'])}">{e(BOTH_HEADING)}</h1>
    {tr}<div class="vid">{_frame(e)}</div>
    <p class="wait">{e(WAIT_NOTE)}</p>
    <div class="cta">
      <div class="one">
        <a class="btn js-go" href="{e(m['page'])}" data-m="{e(m['page'])}" data-w="{e(w['page'])}">{e(m['button'])} <span aria-hidden="true">&rarr;</span></a>
        <p class="note js-note" data-m="{e(m['note'])}" data-w="{e(w['note'])}">{e(m['note'])}</p>
      </div>
      <div class="both">
        <a class="btn" href="{e(m['page'])}">For men <span aria-hidden="true">&rarr;</span></a>
        <a class="btn" href="{e(w['page'])}">For women <span aria-hidden="true">&rarr;</span></a>
      </div>
    </div>
  </div>"""


def script() -> str:
    # No backticks and no dollar-brace: the site's build refuses both.
    return """<script>
(function(){
  var v = '';
  try { v = (new URLSearchParams(location.search).get('v') || '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 8); } catch (e) {}
  var door = /^L?M/.test(v) ? 'm' : (/^L?W/.test(v) ? 'w' : '');
  var box = document.querySelector('.vp');
  if (!box) return;
  var embed = false;
  try { embed = !!new URLSearchParams(location.search).get('embed'); } catch (e) {}
  if (embed) {
    // Shown inside the homepage pop-out: every link opens the full page, not the frame.
    var links = box.querySelectorAll('a');
    for (var i = 0; i < links.length; i++) links[i].setAttribute('target', '_top');
    document.documentElement.classList.add('vp-embed');
  }
  if (!door && v) {
    // A source other than an opener (SITE, IG, LI, YT...): both doors carry it.
    var both = box.querySelectorAll('.both a');
    var SRC = {SITE: 'utm_source=website&utm_medium=homepage', LI: 'utm_source=linkedin&utm_medium=featured',
               IG: 'utm_source=instagram&utm_medium=bio', YT: 'utm_source=youtube&utm_medium=video'};
    var tag = (SRC[v] || 'utm_source=other&utm_medium=link') + '&utm_campaign=video-page&utm_content=' + encodeURIComponent(v);
    for (var j = 0; j < both.length; j++) both[j].href = both[j].getAttribute('href') + '?' + tag;
  }
  if (door) {
    box.setAttribute('data-door', door);
    var h = box.querySelector('.js-h'); if (h) h.textContent = h.getAttribute('data-' + door);
    var n = box.querySelector('.js-note'); if (n) n.textContent = n.getAttribute('data-' + door);
    var go = box.querySelector('.js-go');
    if (go) go.href = go.getAttribute('data-' + door) + '?""" + UTM + """' + encodeURIComponent(v);
  }
  var REVEAL = """ + str(int(REVEAL_AT)) + """, FRAC = """ + str(REVEAL_FRACTION) + """, KEY = 'px-video-reveal';
  function ga(name, params) { try { if (typeof gtag === 'function') gtag('event', name, params); } catch (e) {} }
  var reached = false;
  function reveal(why) {
    // video_reveal = reached the invitation, sent once per visit whether or not the button was already showing.
    if (why && !reached) { reached = true; ga('video_reveal', {version: v || 'none'}); }
    if (!box.classList.contains('locked')) return;
    box.classList.remove('locked');
    try { localStorage.setItem(KEY, '1'); } catch (e) {}
  }
  var ctas = box.querySelectorAll('.cta a');
  for (var k = 0; k < ctas.length; k++) ctas[k].addEventListener('click', function () { ga('video_register_click', {version: v || 'none', watched_to_invitation: reached ? 'yes' : 'no'}); });
  var seen = null; try { seen = localStorage.getItem(KEY); } catch (e) {}
  if (seen) { reveal(''); }
  var frame = document.getElementById('px-yt');
  if (!frame) return;
  var marks = [25, 50, 75, 90], sent = {}, timer = null;
  function tick(p) {
    var t = 0, d = 0;
    try { t = p.getCurrentTime() || 0; d = p.getDuration() || 0; } catch (e) { return; }
    if (REVEAL > 0 ? t >= REVEAL : (d > 0 && t / d >= FRAC)) reveal('time');
    if (d > 0) for (var i = 0; i < marks.length; i++) {
      if (!sent[marks[i]] && t / d * 100 >= marks[i]) { sent[marks[i]] = 1; ga('video_progress', {version: v || 'none', percent: marks[i]}); }
    }
  }
  // The trailer: muted autoplay, sound on tap, then the full video on its button.
  var tr = document.getElementById('px-tr'), snd = document.getElementById('px-snd'), fullBtn = document.getElementById('px-full');
  var player = null, wantFull = false;
  if (tr) {
    // Pick the cut for this screen: landscape where the screen is wider than tall and a landscape cut exists.
    var wrap = tr.parentNode, wideSrc = wrap.getAttribute('data-wide'), useWide = false;
    try { useWide = !!wideSrc && window.matchMedia('(min-aspect-ratio: 1/1) and (min-width: 700px)').matches; } catch (e) {}
    if (useWide) wrap.className += ' wide';
    tr.poster = wrap.getAttribute(useWide ? 'data-wide-poster' : 'data-tall-poster') || '';
    tr.src = useWide ? wideSrc : wrap.getAttribute('data-tall');
    try { var pr = tr.play(); if (pr && pr.catch) pr.catch(function () {}); } catch (e) {}
    var cut = useWide ? 'wide' : 'tall';
    var started = false;
    tr.addEventListener('playing', function () { if (!started) { started = true; ga('trailer_start', {version: v || 'none', cut: cut}); } });
    tr.addEventListener('ended', function () { ga('trailer_end', {version: v || 'none'}); if (snd) snd.style.display = 'none'; });
    // A tap anywhere on the trailer turns the sound on (Daniel, 23 Dec 2026: the corner
    // button alone was too small a target on desktop). After that, a tap pauses or plays.
    wrap.style.cursor = 'pointer';
    wrap.addEventListener('click', function () {
      if (tr.muted) {
        tr.muted = false; if (tr.ended) tr.currentTime = 0;
        try { var pp = tr.play(); if (pp && pp.catch) pp.catch(function () {}); } catch (e) {}
        if (snd) snd.style.display = 'none'; ga('trailer_sound', {version: v || 'none'});
      } else if (tr.paused || tr.ended) {
        if (tr.ended) tr.currentTime = 0;
        try { var pq = tr.play(); if (pq && pq.catch) pq.catch(function () {}); } catch (e) {}
      } else { tr.pause(); }
    });
    if (fullBtn) fullBtn.addEventListener('click', function () {
      try { tr.pause(); } catch (e) {}
      box.classList.add('full'); wantFull = true;
      ga('full_video_click', {version: v || 'none', trailer_seconds: Math.round(tr.currentTime || 0)});
      if (player && player.playVideo) { try { player.playVideo(); } catch (e) {} }
      try { box.querySelector('.vid').scrollIntoView({behavior: 'smooth', block: 'center'}); } catch (e) {}
    });
  }
  window.onYouTubeIframeAPIReady = function () {
    var p = new YT.Player('px-yt', {events: {onStateChange: function (ev) {
      if (ev.data === 1) { if (!timer) timer = setInterval(function () { tick(p); }, 1000); }
      else { if (timer) { clearInterval(timer); timer = null; } tick(p); }
      if (ev.data === 0) reveal('end');
    }, onReady: function () { player = p; if (wantFull) { try { p.playVideo(); } catch (e) {} } }}});
  };
  var s = document.createElement('script'); s.src = 'https://www.youtube.com/iframe_api'; document.head.appendChild(s);
})();
</script>"""
