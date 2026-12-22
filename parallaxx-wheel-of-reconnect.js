/* PARALLAXX TRANSFORMATIONS - Wheel of Reconnect. Wix Custom Element.
   Tag: parallaxx-wheel-of-reconnect
   Self-contained shadow-DOM element (same pattern as parallaxx-home-page.js).
   In the Wix editor: add a Custom Element, Source = this file's URL,
   Tag name = parallaxx-wheel-of-reconnect, and turn the site Header + Footer
   ON (this is a section, not a full-bleed page) or OFF to taste.

   EDITING THE CONTENT: everything a coach needs to change (segment names,
   descriptions, colours, intro copy) lives in the CONFIG block below.
   Nothing else needs touching. */
(function(){
  if (customElements.get('parallaxx-wheel-of-reconnect')) return;

  /* ============================================================
     CONFIG - EDIT THIS BLOCK ONLY
     ============================================================ */
  var CONFIG = {
    title: "The Wheel of Reconnect",
    eyebrow: "Checking back in with yourself",
    intro: [
      "Ten areas of your life, each scored from 1 to 7 for where it's at right now. Go with your first answer, because the longer you think about it the more you'll talk yourself into a different number. Score it as it is today, even if that's lower than you'd like.",
      "Many of us put everything into an area or two and let the others slide without noticing. The wheel is where you get to see where that's happening for you."
    ],
    introFoot: "Takes about five minutes. Nothing is saved or sent, your answers stay on this screen.",
    revealFoot: "Nothing here has been saved or sent. Download your wheel if you'd like to keep it, because once you leave this page it's gone.",
    maxScore: 7,

    // Palette - Parallaxx Transformations brand colours, as on the Priority Audit.
    //  navy #04122A · gold #E8C65F · cream #F1ECE1 · coral #FF501F · slate #7C89A3 · mist #B1BFD7
    colors: {
      bg:        "#04122A",  // px-navy-deep, the page
      ink:       "#F1ECE1",  // px-cream, headings and labels
      muted:     "#B1BFD7",  // px-mist, body copy
      brand:     "#FF501F",  // px-coral, the main button
      brandSoft: "#7C89A3",  // px-slate
      accent:    "#E8C65F",  // px-gold, eyebrows and the selected outline
      line:      "#1C2F50",  // rings and borders on navy
      card:      "#0A1C3A"   // the question card
    },

    // The 10 areas, grouped into 3 pillars. Each pillar is a brand colour family,
    // shaded light to deep, so the pillars read as groups on navy.
    //  Inner Self        -> GOLD family
    //  Connected Self    -> CORAL family
    //  Professional Self -> BLUE family
    segments: [
      { name: "Mindset",                pillar: "Inner Self",        color: "#F5E3A6",
        desc: "The thoughts and beliefs running underneath your habits, and the way you speak to yourself when things get hard." },
      { name: "Emotions",               pillar: "Inner Self",        color: "#E8C65F",
        desc: "How much you let yourself feel what's going on for you, instead of numbing it out or pushing it down." },
      { name: "Passion & Inspiration",  pillar: "Inner Self",        color: "#D9B24A",
        desc: "What lights you up and pulls you in, where you lose track of time and it feels more like play." },
      { name: "Physical Health",        pillar: "Inner Self",        color: "#C79C33",
        desc: "How you're looking after your body. Food, movement, sleep, and the energy you've got left at the end of the day." },
      { name: "Friends & Family",       pillar: "Connected Self",    color: "#FF8A5F",
        desc: "The people close to you and how supported you feel by them. The quality of your relationships determines the quality of your life, right?" },
      { name: "Intimate Relationship",  pillar: "Connected Self",    color: "#F2552A",
        desc: "The closeness you have with your partner, or the closeness you want, and how much of yourself you let them see." },
      { name: "Recreational Activities",pillar: "Connected Self",    color: "#D33F17",
        desc: "The things you do purely because you enjoy them, and how often they make it into your calendar." },
      { name: "Intellectual & Learning",pillar: "Professional Self", color: "#9DB8F0",
        desc: "Feeding your mind and building skills, and that sense of growth when you're getting better at something that matters to you." },
      { name: "Business or Career",     pillar: "Professional Self", color: "#6E98E6",
        desc: "Work that means something to you. Waking up curious about the day instead of counting down to the weekend." },
      { name: "Wealth & Contribution",  pillar: "Professional Self", color: "#4E7FD6",
        desc: "The money coming in, the freedom it gives you, and what you're able to contribute back to the people and causes you care about." }
    ]
  };
  /* ============================================================
     END CONFIG - no need to edit below this line
     ============================================================ */

  var CSS = `
  *{box-sizing:border-box;margin:0;padding:0;}
  :host{
    display:block;
    --bg:#04122A; --ink:#F1ECE1; --muted:#B1BFD7;
    --brand:#FF501F; --brand-lift:#FF6A3D; --brand-soft:#7C89A3; --accent:#E8C65F;
    --line:#1C2F50; --card:#0A1C3A;
    font-family:'Montserrat',system-ui,-apple-system,Segoe UI,Roboto,sans-serif;
  }
  #wor-root{
    background:var(--bg);
    color:var(--muted);
    line-height:1.6;
    -webkit-font-smoothing:antialiased;
    padding:clamp(56px,9vw,112px) 16px clamp(56px,8vw,96px);
  }
  .app{ width:100%; max-width:640px; margin:0 auto; }

  /* Screens */
  .screen{display:none; animation:worfade .45s ease both;}
  .screen.active{display:block;}
  @keyframes worfade{from{opacity:0; transform:translateY(8px);} to{opacity:1; transform:translateY(0);}}

  /* Type */
  .eyebrow{text-transform:uppercase; letter-spacing:.22em; font-size:12px; font-weight:700; color:var(--accent); margin:0 0 18px;}
  h1,h2{font-family:'Poppins','Montserrat',sans-serif; font-weight:300; color:var(--ink); letter-spacing:-.01em;}
  h1{font-size:clamp(34px,6.4vw,52px); line-height:1.1; margin:0 0 26px;}
  .lead p{font-size:17px; margin:0 0 16px; color:var(--muted);}
  .lead p:last-child{margin-bottom:34px;}
  .intro{text-align:center;}
  .intro .lead{max-width:560px; margin:0 auto;}

  /* Buttons: squared corners, coral for the main action */
  .btn{appearance:none; border:1px solid transparent; cursor:pointer; font-family:inherit; font-weight:700; font-size:15px; letter-spacing:.01em; padding:15px 28px; border-radius:6px; background:var(--brand); color:#fff; transition:background .2s, border-color .2s, color .2s, opacity .2s;}
  .btn:hover{background:var(--brand-lift);}
  .btn:focus-visible,.level:focus-visible,.note-field:focus-visible{outline:2px solid var(--accent); outline-offset:3px;}
  .btn:disabled{opacity:.35; cursor:not-allowed;}
  .btn.secondary{background:transparent; color:var(--ink); border-color:rgba(177,191,215,.45);}
  .btn.secondary:hover{border-color:var(--accent); color:var(--accent);}
  .btn.ghost{background:transparent; color:var(--brand-soft); padding-left:4px; padding-right:4px;}
  .btn.ghost:hover{color:var(--ink);}
  .btn-row{display:flex; gap:12px; align-items:center; flex-wrap:wrap; justify-content:center;}
  .footer-note{text-align:center; color:var(--brand-soft); font-size:13px; margin-top:22px;}

  /* Progress */
  .progress-wrap{margin:0 0 26px;}
  .progress-meta{display:flex; justify-content:space-between; font-size:12px; letter-spacing:.2em; text-transform:uppercase; color:var(--accent); margin-bottom:10px; font-weight:700;}
  .progress-meta #progPct{color:var(--brand-soft);}
  .progress-track{height:3px; background:var(--line); overflow:hidden;}
  .progress-bar{height:100%; width:0; background:var(--accent); transition:width .4s ease;}

  /* The question card, as on the Priority Audit */
  .card{background:var(--card); border:1px solid var(--line); border-left:3px solid var(--accent); border-radius:10px; padding:34px 32px 30px;}
  .seg-head{display:flex; align-items:center; gap:14px; margin:0 0 14px;}
  .seg-dot{width:34px; height:34px; border-radius:6px; display:flex; align-items:center; justify-content:center; color:#04122A; font-weight:800; font-size:15px; flex:none;}
  .seg-pillar{text-transform:uppercase; letter-spacing:.2em; font-size:11px; font-weight:700;}
  .seg-title{font-size:clamp(26px,5vw,32px); line-height:1.15; margin:0 0 10px;}
  .seg-desc{color:var(--muted); font-size:16px; margin:0 0 26px;}

  .levels{display:flex; gap:8px; align-items:flex-end; height:140px; margin:0 0 10px;}
  .level{flex:1; height:100%; border-radius:6px; border:1px solid var(--line); background:rgba(18,35,63,.55); cursor:pointer; position:relative; transition:border-color .15s; display:flex; align-items:flex-end; justify-content:center; padding-bottom:8px; color:var(--muted); font-weight:700; font-size:14px; overflow:hidden; font-family:inherit;}
  .level:hover{border-color:rgba(232,198,95,.6);}
  .level .fill{position:absolute; left:0; right:0; bottom:0; top:0; background:var(--seg-color, var(--accent)); transform:scaleY(0); transform-origin:bottom; transition:transform .25s cubic-bezier(.34,1.3,.5,1);}
  .level.filled .fill{transform:scaleY(1);}
  .level .num{position:relative; z-index:2; transition:color .2s;}
  .level.filled .num{color:#04122A;}
  .scale-labels{display:flex; justify-content:space-between; gap:12px; font-size:12px; color:var(--brand-soft); margin:0 0 26px; font-weight:600;}
  .scale-labels span:last-child{text-align:right;}

  .note-label{font-size:12px; letter-spacing:.16em; text-transform:uppercase; font-weight:700; color:var(--brand-soft); margin:0 0 8px; display:block;}
  .note-field{width:100%; border:1px solid var(--line); border-radius:6px; padding:12px 14px; font-family:inherit; font-size:16px; color:var(--ink); resize:none; background:rgba(4,18,42,.6); margin:0 0 26px;}
  .note-field::placeholder{color:#5E6B85;}
  .note-field:focus{outline:none; border-color:var(--accent);}

  .nav-row{display:flex; justify-content:space-between; align-items:center; gap:12px;}

  /* Reveal */
  .reveal-head{text-align:center; margin-bottom:10px;}
  .reveal-head h2{font-size:clamp(32px,6vw,46px); line-height:1.1; margin:0 0 12px;}
  .reveal-head p{color:var(--muted); margin:0 auto; font-size:17px; max-width:460px;}
  .reveal-head .eyebrow{color:var(--accent); font-size:12px; margin:0 0 16px; max-width:none;}
  .canvas-wrap{display:flex; justify-content:center; align-items:center; margin:6px 0 6px;}
  #wheel{width:100%; max-width:600px; height:auto; display:block;}
  .avg{text-align:center; font-family:'Poppins','Montserrat',sans-serif; font-weight:300; font-size:19px; color:var(--ink); margin:0 0 22px;}
  .avg b{font-weight:500; color:var(--accent);}

  .pillars{display:grid; grid-template-columns:repeat(3,1fr); gap:22px; border-top:1px solid var(--line); padding-top:22px;}
  .pillar h3{font-size:11px; letter-spacing:.2em; text-transform:uppercase; font-weight:700; margin:0 0 10px;}
  .summary-item{display:flex; align-items:center; gap:10px; font-size:14px; padding:5px 0;}
  .summary-swatch{width:10px; height:10px; border-radius:2px; flex:none;}
  .summary-name{flex:1; color:var(--muted);}
  .summary-score{font-weight:700; color:var(--ink);}
  .reveal-actions{margin-top:30px;}

  @media (max-width:600px){
    .card{padding:26px 20px 24px;}
    .levels{height:120px; gap:6px;}
    .pillars{grid-template-columns:1fr; gap:18px;}
    .reveal-actions .btn{width:100%;}
  }`;

  var HTML = `
  <div id="wor-root">
    <div class="app">

        <section class="screen active intro" id="screen-intro">
          <p class="eyebrow" id="introEyebrow"></p>
          <h1 id="introTitle">The Wheel of Reconnect</h1>
          <div class="lead" id="introLead"></div>
          <div class="btn-row"><button class="btn" id="startBtn">Start my wheel</button></div>
          <p class="footer-note" id="introFoot"></p>
        </section>

        <section class="screen" id="screen-rate">
          <div class="progress-wrap">
            <div class="progress-meta">
              <span id="progLabel"></span>
              <span id="progPct">0%</span>
            </div>
            <div class="progress-track"><div class="progress-bar" id="progBar"></div></div>
          </div>

          <div class="card">
            <div class="seg-head">
              <div class="seg-dot" id="segDot">1</div>
              <p class="seg-pillar" id="segPillar"></p>
            </div>
            <h2 class="seg-title" id="segTitle">Area</h2>
            <p class="seg-desc" id="segDesc"></p>

            <div class="levels" id="levels" role="radiogroup" aria-label="Your score, 1 to 7"></div>
            <div class="scale-labels"><span>1 · Running on empty</span><span>7 · Exactly how I want it</span></div>

            <label class="note-label" for="noteField">A few words on your number, if you want to</label>
            <textarea class="note-field" id="noteField" rows="2" placeholder="Whatever's true for you right now"></textarea>

            <div class="nav-row">
              <button class="btn ghost" id="backBtn">&larr; Back</button>
              <button class="btn" id="nextBtn" disabled>Next &rarr;</button>
            </div>
          </div>
        </section>

        <section class="screen" id="screen-reveal">
          <div class="reveal-head">
            <p class="eyebrow">The Wheel of Reconnect</p>
            <h2 id="revealTitle">Your wheel</h2>
            <p id="revealSub">So how smooth is your ride right now, and where's it pulling?</p>
          </div>
          <div class="canvas-wrap"><canvas id="wheel" width="860" height="740" role="img" aria-label="Your Wheel of Reconnect"></canvas></div>
          <p class="avg" id="avgLine"></p>
          <div class="pillars" id="summary"></div>
          <div class="btn-row reveal-actions">
            <button class="btn" id="downloadBtn">Download my wheel</button>
            <button class="btn secondary" id="restartBtn">Start again</button>
          </div>
          <p class="footer-note" id="revealFoot"></p>
        </section>

    </div>
  </div>`;

  /* ---------- Shared helpers (same as other Parallaxx pages) ---------- */
  function addFonts(){
    if (document.getElementById('px-fonts')) return;
    var p1=document.createElement('link'); p1.rel='preconnect'; p1.href='https://fonts.googleapis.com'; document.head.appendChild(p1);
    var p2=document.createElement('link'); p2.rel='preconnect'; p2.href='https://fonts.gstatic.com'; p2.crossOrigin=''; document.head.appendChild(p2);
    var l=document.createElement('link'); l.id='px-fonts'; l.rel='stylesheet';
    l.href='https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800&family=Poppins:wght@300;400;500&display=swap';
    document.head.appendChild(l);
  }
  function collapseAncestors(host){
    try{ var h=host.getBoundingClientRect().height; if(h<50) return;
      var n=host.parentElement,guard=0;
      while(n && n!==document.body && guard++<14){ if(n.getBoundingClientRect().height>h+600){ n.style.height='auto'; n.style.minHeight='0px'; } n=n.parentElement; }
    }catch(e){}
  }

  /* ---------- The tool ---------- */
  function boot(root){
    var host = root.host;
    var segs = CONFIG.segments;
    var MAX  = CONFIG.maxScore;
    var scores = new Array(segs.length).fill(0);
    var notes  = new Array(segs.length).fill("");
    var current = 0;

    var $ = function(id){ return root.getElementById(id); };

    // Theme -> CSS vars on the root wrapper (cascades to all children)
    (function applyTheme(){
      var c = CONFIG.colors, s = $('wor-root').style;
      s.setProperty('--bg', c.bg);
      s.setProperty('--ink', c.ink);
      s.setProperty('--muted', c.muted);
      s.setProperty('--brand', c.brand);
      s.setProperty('--brand-soft', c.brandSoft);
      s.setProperty('--accent', c.accent);
      s.setProperty('--line', c.line);
      if(c.card) s.setProperty('--card', c.card);
      $('introTitle').textContent = CONFIG.title;
      $('introEyebrow').textContent = CONFIG.eyebrow;
      var lead = $('introLead');
      [].concat(CONFIG.intro).forEach(function(t){ var p=document.createElement('p'); p.textContent=t; lead.appendChild(p); });
      $('introFoot').textContent = CONFIG.introFoot;
      $('revealFoot').textContent = CONFIG.revealFoot;
    })();

    function show(screen){
      var all = root.querySelectorAll('.screen');
      for(var i=0;i<all.length;i++) all[i].classList.remove('active');
      $(screen).classList.add('active');
      // Bring the tool to the top of the viewport if it has scrolled off-screen
      var top = host.getBoundingClientRect().top;
      if(top < -20 || top > 140){ try{ host.scrollIntoView({behavior:'smooth', block:'start'}); }catch(e){} }
    }

    function renderLevels(){
      var wrap = $('levels'); wrap.innerHTML = '';
      var seg = segs[current];
      for(var i=1;i<=MAX;i++){
        var b = document.createElement('button');
        b.type = 'button';
        b.className = 'level';
        b.setAttribute('role','radio');
        b.setAttribute('aria-label', i+' out of '+MAX);
        b.style.setProperty('--seg-color', seg.color);
        b.innerHTML = '<span class="fill"></span><span class="num">'+i+'</span>';
        (function(val){ b.addEventListener('click', function(){ setScore(val); }); })(i);
        wrap.appendChild(b);
      }
      paintLevels();
    }
    function paintLevels(){
      var blocks = root.querySelectorAll('#levels .level');
      var val = scores[current];
      blocks.forEach(function(b,idx){
        if(idx < val) b.classList.add('filled'); else b.classList.remove('filled');
        b.setAttribute('aria-checked', idx+1 === val ? 'true' : 'false');
      });
      $('nextBtn').disabled = val === 0;
    }
    function setScore(v){ scores[current] = v; paintLevels(); }

    function renderSegment(){
      var seg = segs[current];
      $('segDot').textContent = current+1;
      $('segDot').style.background = seg.color;
      $('segPillar').textContent = seg.pillar || '';
      $('segPillar').style.color = seg.color;
      $('segTitle').textContent = seg.name;
      $('segDesc').textContent = seg.desc;
      $('noteField').value = notes[current] || '';
      $('progLabel').textContent = 'Area '+(current+1)+' of '+segs.length;
      var pct = Math.round((current)/segs.length*100);
      $('progPct').textContent = pct + '%';
      $('progBar').style.width = pct + '%';
      $('backBtn').style.visibility = current === 0 ? 'hidden' : 'visible';
      $('nextBtn').innerHTML = current === segs.length-1 ? 'Show me my wheel' : 'Next &rarr;';
      renderLevels();
    }

    // Navigation
    $('startBtn').addEventListener('click', function(){ current=0; renderSegment(); show('screen-rate'); });
    $('backBtn').addEventListener('click', function(){
      notes[current] = $('noteField').value;
      if(current>0){ current--; renderSegment(); }
    });
    $('nextBtn').addEventListener('click', function(){
      if(scores[current]===0) return;
      notes[current] = $('noteField').value;
      if(current < segs.length-1){ current++; renderSegment(); }
      else { $('progBar').style.width='100%'; $('progPct').textContent='100%'; goReveal(); }
    });
    $('restartBtn').addEventListener('click', function(){
      for(var i=0;i<scores.length;i++){ scores[i]=0; notes[i]=''; }
      current=0; show('screen-intro');
    });

    function goReveal(){ buildSummary(); show('screen-reveal'); setTimeout(animateWheel, 350); }

    function average(){ return (scores.reduce(function(a,b){return a+b;},0)/segs.length).toFixed(1); }
    function buildSummary(){
      var sum = $('summary'); sum.innerHTML = '';
      var groups = [];
      segs.forEach(function(s,i){
        var g = groups.filter(function(x){ return x.name === s.pillar; })[0];
        if(!g){ g = { name:s.pillar, color:s.color, items:[] }; groups.push(g); }
        g.items.push(i);
      });
      groups.forEach(function(g){
        var col = document.createElement('div'); col.className = 'pillar';
        var h = document.createElement('h3'); h.textContent = g.name; h.style.color = segs[g.items[1] != null ? g.items[1] : g.items[0]].color;
        col.appendChild(h);
        g.items.forEach(function(i){
          var row = document.createElement('div'); row.className = 'summary-item';
          row.innerHTML = '<span class="summary-swatch" style="background:'+segs[i].color+'"></span><span class="summary-name"></span><span class="summary-score">'+scores[i]+'</span>';
          row.querySelector('.summary-name').textContent = segs[i].name;
          col.appendChild(row);
        });
        sum.appendChild(col);
      });
      $('avgLine').innerHTML = 'Your average across all ten areas: <b>'+average()+'</b> out of '+MAX;
    }

    // Canvas wheel
    var canvas = $('wheel');
    var ctx = canvas.getContext('2d');
    var DPR = Math.min(window.devicePixelRatio||1, 2);
    var W = 860, H = 740;
    canvas.width = W*DPR; canvas.height = H*DPR;
    ctx.scale(DPR,DPR);
    var CX = W/2, CY = H/2, R = 240, N = segs.length, START = -Math.PI/2;
    var LABEL_FONT = "600 20px 'Montserrat',-apple-system,Segoe UI,Roboto,sans-serif";

    function hexToRgba(hex, a){
      var h = hex.replace('#','');
      var n = parseInt(h.length===3 ? h.split('').map(function(x){return x+x;}).join('') : h, 16);
      return 'rgba('+((n>>16)&255)+','+((n>>8)&255)+','+(n&255)+','+a+')';
    }
    function wrapLabel(text, x, y){
      var words = text.split(' ');
      if(words.length<=1 || text.length<=12){ ctx.fillText(text,x,y); return; }
      var mid = Math.ceil(words.length/2);
      ctx.fillText(words.slice(0,mid).join(' '), x, y-11);
      ctx.fillText(words.slice(mid).join(' '), x, y+11);
    }
    function drawGrid(){
      ctx.lineWidth = 1;
      for(var ring=1; ring<=MAX; ring++){
        ctx.beginPath();
        ctx.strokeStyle = ring===MAX ? 'rgba(177,191,215,.55)' : CONFIG.colors.line;
        ctx.arc(CX,CY, R*ring/MAX, 0, Math.PI*2); ctx.stroke();
      }
      ctx.font = LABEL_FONT;
      for(var i=0;i<N;i++){
        var a = START + i*2*Math.PI/N;
        ctx.beginPath(); ctx.strokeStyle = CONFIG.colors.line;
        ctx.moveTo(CX,CY); ctx.lineTo(CX+Math.cos(a)*R, CY+Math.sin(a)*R); ctx.stroke();
        var la = START + (i+0.5)*2*Math.PI/N;
        var lx = CX+Math.cos(la)*(R+24);
        var ly = CY+Math.sin(la)*(R+24);
        lx = Math.max(90, Math.min(W-90, lx));
        ctx.fillStyle = CONFIG.colors.ink;
        ctx.textAlign = Math.abs(Math.cos(la))<0.25 ? 'center' : (Math.cos(la)>0?'left':'right');
        ctx.textBaseline = 'middle';
        wrapLabel(segs[i].name, lx, ly);
      }
    }
    function drawWheel(t){
      ctx.clearRect(0,0,W,H);
      drawGrid();
      var sliceA = 2*Math.PI/N, i, ac, rad, px, py;
      for(i=0;i<N;i++){
        var a0 = START + i*sliceA, a1 = a0 + sliceA;
        rad = R * (scores[i]/MAX) * t;
        ctx.beginPath(); ctx.moveTo(CX,CY); ctx.arc(CX,CY, rad, a0, a1); ctx.closePath();
        ctx.fillStyle = hexToRgba(segs[i].color, 0.85); ctx.fill();
        ctx.strokeStyle = CONFIG.colors.bg; ctx.lineWidth = 2; ctx.stroke();
      }
      ctx.beginPath();
      for(i=0;i<N;i++){
        ac = START + (i+0.5)*sliceA; rad = R*(scores[i]/MAX)*t;
        px = CX+Math.cos(ac)*rad; py = CY+Math.sin(ac)*rad;
        if(i===0) ctx.moveTo(px,py); else ctx.lineTo(px,py);
      }
      ctx.closePath(); ctx.lineWidth = 2; ctx.strokeStyle = CONFIG.colors.ink; ctx.stroke();
      for(i=0;i<N;i++){
        ac = START + (i+0.5)*sliceA; rad = R*(scores[i]/MAX)*t;
        px = CX+Math.cos(ac)*rad; py = CY+Math.sin(ac)*rad;
        ctx.beginPath(); ctx.arc(px,py,6,0,Math.PI*2);
        ctx.fillStyle = segs[i].color; ctx.fill();
        ctx.lineWidth = 2.5; ctx.strokeStyle = CONFIG.colors.bg; ctx.stroke();
      }
      ctx.beginPath(); ctx.arc(CX,CY,4,0,Math.PI*2); ctx.fillStyle = CONFIG.colors.ink; ctx.fill();
    }
    function animateWheel(){
      var dur = 1200, startTs = null;
      function frame(ts){
        if(!startTs) startTs = ts;
        var p = Math.min((ts-startTs)/dur, 1);
        drawWheel(1 - Math.pow(1-p, 3));
        if(p<1) requestAnimationFrame(frame);
      }
      requestAnimationFrame(frame);
    }

    // Download PNG
    $('downloadBtn').addEventListener('click', function(){
      var pad = 50, headH = 96;
      var out = document.createElement('canvas');
      out.width = W + pad*2; out.height = H + pad*2 + headH;
      var o = out.getContext('2d');
      o.fillStyle = CONFIG.colors.bg; o.fillRect(0,0,out.width,out.height);
      o.fillStyle = CONFIG.colors.ink; o.textAlign = 'center';
      o.font = "300 40px 'Poppins','Montserrat',sans-serif";
      o.fillText(CONFIG.title, out.width/2, 60);
      o.font = "600 19px 'Montserrat',-apple-system,Segoe UI,Roboto,sans-serif";
      o.fillStyle = CONFIG.colors.muted;
      o.fillText('Average across all ten areas: '+average()+' out of '+MAX, out.width/2, 92);
      o.drawImage(canvas, pad, headH+pad, W, H);
      var link = document.createElement('a');
      link.download = 'my-wheel-of-reconnect.png';
      link.href = out.toDataURL('image/png');
      link.click();
    });
  }

  class ParallaxxWheelOfReconnect extends HTMLElement {
    connectedCallback(){
      if (this._mounted) return; this._mounted = true;
      addFonts();
      var shadow = this.attachShadow({mode:'open'});
      shadow.innerHTML = '<style>'+CSS+'</style>'+HTML;
      var host = this;
      try{ boot(shadow); }catch(e){ console.error('[px-wheel] boot failed:', e); }
      requestAnimationFrame(function(){ collapseAncestors(host); });
      [400,1200,2500].forEach(function(t){ setTimeout(function(){ collapseAncestors(host); }, t); });
      window.addEventListener('resize', function(){ collapseAncestors(host); }, {passive:true});
    }
  }
  customElements.define('parallaxx-wheel-of-reconnect', ParallaxxWheelOfReconnect);
})();
