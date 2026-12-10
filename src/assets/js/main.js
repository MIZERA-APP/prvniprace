/* První práce – interakce. GSAP + ScrollTrigger + SplitText + Lenis.
   Efekty BlurText, CountUp, SpotlightCard a Magnet vycházejí z React Bits (převedeno do čistého JS). */
{
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const hdr = document.querySelector('.hdr');
  const nav = document.getElementById('nav');
  const burger = document.querySelector('.burger');

  /* menu na mobilu */
  if (burger && nav) {
    burger.addEventListener('click', () => {
      const open = nav.classList.toggle('open');
      burger.setAttribute('aria-expanded', open);
    });
    nav.querySelectorAll('a').forEach(a => a.addEventListener('click', () => {
      nav.classList.remove('open'); burger.setAttribute('aria-expanded', 'false');
    }));
  }
  const onScroll = () => hdr && hdr.classList.toggle('scrolled', scrollY > 8);
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  /* SpotlightCard – světlo sleduje kurzor */
  document.querySelectorAll('.card').forEach(c => c.addEventListener('pointermove', e => {
    const r = c.getBoundingClientRect();
    c.style.setProperty('--mx', (e.clientX - r.left) + 'px');
    c.style.setProperty('--my', (e.clientY - r.top) + 'px');
  }));

  /* formuláře: odeslání na endpoint (data-endpoint), jinak předvyplněný e-mail */
  document.querySelectorAll('form[data-form]').forEach(f => {
    f.addEventListener('submit', async e => {
      e.preventDefault();
      const msg = f.querySelector('.form-msg');
      if (f.querySelector('.hp input')?.value) return;
      const data = new FormData(f);
      const ep = f.dataset.endpoint;
      const show = (t) => { msg.textContent = t; msg.classList.add('show'); };
      if (ep) {
        try {
          const r = await fetch(ep, { method: 'POST', body: data, headers: { Accept: 'application/json' } });
          if (!r.ok) throw 0;
          f.reset(); show('Díky! Zpráva dorazila. Ozvu se ti s návrhem termínu.');
        } catch { show('Zprávu se nepodařilo odeslat. Napiš mi prosím přímo na prvniprace@gmail.com.'); }
        return;
      }
      const body = [...data.entries()].filter(([k]) => k !== 'souhlas' && k !== '_gotcha')
        .map(([k, v]) => `${k}: ${v}`).join('\n');
      location.href = `mailto:prvniprace@gmail.com?subject=${encodeURIComponent(f.dataset.subject || 'Poptávka z webu')}&body=${encodeURIComponent(body)}`;
      show('Otevírám tvůj e-mail s předvyplněnou zprávou. Kdyby se nic nestalo, napiš na prvniprace@gmail.com.');
    });
  });

  /* předvýběr služby z odkazu (#objednat-mentoring apod.) */
  const sel = document.querySelector('select[name="Služba"]');
  if (sel && location.hash.startsWith('#objednat-')) {
    const key = location.hash.slice(10);
    const o = [...sel.options].find(o => o.dataset.key === key);
    if (o) sel.value = o.value;
  }

  if (!reduce && window.gsap) {
    document.documentElement.classList.add('js');
    gsap.registerPlugin(ScrollTrigger, SplitText);

    /* Lenis – plynulý scroll napojený na ScrollTrigger */
    if (window.Lenis) {
      const lenis = new Lenis({ lerp: 0.11, anchors: { offset: -96 } });
      lenis.on('scroll', ScrollTrigger.update);
      gsap.ticker.add(t => lenis.raf(t * 1000));
      gsap.ticker.lagSmoothing(0);
    }

    /* BlurText – titulek se skládá po slovech */
    document.querySelectorAll('[data-blur]').forEach(el => {
      const s = new SplitText(el, { type: 'words' });
      gsap.from(s.words, { opacity: 0, filter: 'blur(10px)', y: 18, duration: .8, ease: 'power3.out', stagger: .06, delay: .1 });
    });

    /* odhalení sekcí */
    gsap.utils.toArray('.reveal').forEach(el => gsap.to(el, {
      opacity: 1, y: 0, duration: .8, ease: 'power3.out',
      scrollTrigger: { trigger: el, start: 'top 88%', once: true }
    }));

    /* CountUp */
    document.querySelectorAll('[data-count]').forEach(el => {
      const end = +el.dataset.count, o = { v: 0 };
      gsap.to(o, { v: end, duration: 1.6, ease: 'power2.out',
        scrollTrigger: { trigger: el, start: 'top 90%', once: true },
        onUpdate: () => el.textContent = Math.round(o.v) });
    });

    /* Magnet – tlačítka se lehce přitahují ke kurzoru */
    if (matchMedia('(hover:hover)').matches) document.querySelectorAll('[data-magnet]').forEach(b => {
      const x = gsap.quickTo(b, 'x', { duration: .4, ease: 'power3' }), y = gsap.quickTo(b, 'y', { duration: .4, ease: 'power3' });
      b.addEventListener('pointermove', e => { const r = b.getBoundingClientRect(); x((e.clientX - r.left - r.width / 2) * .25); y((e.clientY - r.top - r.height / 2) * .35); });
      b.addEventListener('pointerleave', () => { x(0); y(0); });
    });

    /* převozník: loďka jede po laně se scrollem */
    const boat = document.getElementById('boat');
    if (boat) {
      gsap.fromTo(boat, { x: 40 }, { x: 450, ease: 'none',
        scrollTrigger: { trigger: '.scene', start: 'top 75%', end: 'bottom top', scrub: .6 } });
      gsap.to('#boat-bob', { y: -5, rotation: 1.2, transformOrigin: '50% 100%', duration: 1.8, ease: 'sine.inOut', yoyo: true, repeat: -1 });
      gsap.to('.waves', { x: -120, duration: 9, ease: 'none', repeat: -1 });
      gsap.to('.win', { opacity: 1, stagger: { each: .12, from: 'random' }, duration: .5,
        scrollTrigger: { trigger: '.scene', start: 'top 60%', end: 'bottom top', scrub: true } });
    }
  }
}

/* ---------- hra: Zvládneš pohovor? ---------- */
{
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const DIM = ['Konkrétnost', 'Motivace a zájem', 'Sebejistota', 'Upřímnost'];
  const TIP = ['Podpírej tvrzení příklady: situace, co jsi udělal, jaký byl výsledek.', 'Zjisti si o firmě nebo škole předem něco konkrétního a propoj to se sebou.', 'Neomlouvej se a nezlehčuj. Ale ani nepřeháněj, personalista pozná přestřelení.', 'Neuhýbej a nemlž. Přiznaná slabina s plánem působí líp než dokonalost.'];
  const REACT = {
    hi: ['Personalista přikývne a něco si zapíše.', 'Personalista se usměje: „To je zajímavé.“', 'Personalista se nakloní blíž. Zaujalo ho to.'],
    mid: ['Personalista kývne, ale nic si nepíše.', '„Dobře…“ a chvíli mlčí.', 'Personalista se podívá do papírů.'],
    lo: ['Personalista zvedne obočí.', 'Krátká pauza. „Aha.“', 'Personalista si udělá poznámku. Netváří se nadšeně.']
  };
  const FACES = { hi: ['M48 82 q12 10 24 0', 'M40 54 l12 -4', 'M68 50 l12 4'], mid: ['M50 84 q10 0 20 0', 'M40 56 l12 -2', 'M68 54 l12 2'], lo: ['M50 87 q10 -6 20 0', 'M40 52 l12 4', 'M68 56 l12 -4'], wait: ['M50 84 q10 0 20 0', 'M40 56 l12 -2', 'M68 54 l12 2'] };
  const pickR = a => a[Math.floor(Math.random() * a.length)];
  const shuffle = a => a.map(x => [Math.random(), x]).sort((p, q) => p[0] - q[0]).map(x => x[1]);
  const sum = a => a.s.reduce((x, y) => x + y, 0);

  document.querySelectorAll('[data-game]').forEach(root => {
    const tracks = JSON.parse(root.parentElement.querySelector('.g-data').textContent);
    const $ = k => root.querySelector(`[data-g="${k}"]`);
    const main = $('main');
    const navBtn = document.querySelector('.hdr .nav .btn');
    const contactBase = navBtn ? navBtn.getAttribute('href') : '/kontakt/';
    let tr, queue, asked, log, timed, tick, left, locked, cur;
    const draw = () => { $('timer').style.width = (left / 30 * 100) + '%'; $('secs').textContent = left + ' s'; $('timerwrap').classList.toggle('hurry', left <= 8); };
    const startTick = () => { stopTimer(); tick = setInterval(() => { left--; draw(); if (left <= 0) answer(cur.q, null, cur.follow, null); }, 1000); };

    const face = k => {
      const f = FACES[k];
      root.querySelector('[data-mouth]').setAttribute('d', f[0]);
      root.querySelector('[data-brow="l"]').setAttribute('d', f[1]);
      root.querySelector('[data-brow="r"]').setAttribute('d', f[2]);
      if (!reduce && window.gsap) gsap.fromTo(root.querySelector('.g-face'), { scale: .94 }, { scale: 1, duration: .5, ease: 'back.out(3)' });
    };
    const enter = () => { if (!reduce && window.gsap) gsap.from(main.children, { opacity: 0, y: 14, duration: .4, stagger: .04, ease: 'power2.out' }); };
    const dots = () => {
      const total = tr ? tr.qs.length : 0;
      $('dots').innerHTML = Array.from({ length: total }, (_, k) => `<span class="${k < asked ? 'on' : k === asked ? 'now' : ''}"></span>`).join('');
    };
    const stopTimer = () => { clearInterval(tick); tick = null; };

    const intro = () => {
      stopTimer(); tr = null; face('wait');
      $('role').innerHTML = '<span>Pohovor</span><b>Vyber si pozici</b>';
      $('react').textContent = 'Personalista čeká, až si vybereš.';
      $('timerwrap').hidden = true; $('dots').innerHTML = '';
      main.innerHTML = `<span class="g-step">Krok 1: kam se hlásíš?</span><p class="g-q">Vyber si pohovor</p>
        <div class="g-tracks">${tracks.map(t => `<button class="g-track" data-id="${esc(t.id)}"><b>${esc(t.name)}</b><span class="g-trole">${esc(t.role)}</span><span class="muted small">${esc(t.desc)}</span></button>`).join('')}</div>
        <label class="g-opt-time"><input type="checkbox" checked data-g="timed"> Časový limit 30 vteřin na odpověď</label>`;
      main.querySelectorAll('.g-track').forEach(b => b.addEventListener('click', () => start(b.dataset.id)));
      enter();
    };

    const start = id => {
      tr = tracks.find(t => t.id === id);
      timed = main.querySelector('[data-g="timed"]').checked;
      queue = tr.qs.slice(); asked = 0; log = [];
      $('role').innerHTML = `<span>${esc(tr.name)}</span><b>${esc(tr.role)}</b>`;
      $('react').textContent = 'Personalista si prohlíží tvůj životopis.';
      ask(queue.shift(), false);
    };

    const ask = (q, follow) => {
      locked = false; dots(); face('wait');
      const opts = shuffle(q.a);
      main.innerHTML = `<span class="g-step">${follow ? 'Doplňující otázka' : `Otázka ${asked + 1} z ${tr.qs.length}`}</span><p class="g-q">„${esc(q.q)}“</p>
        <div class="g-opts">${opts.map((o, k) => `<button class="g-opt" data-k="${k}"><kbd>${k + 1}</kbd><span>${esc(o.t)}</span></button>`).join('')}</div>`;
      main.querySelectorAll('.g-opt').forEach(b => b.addEventListener('click', () => answer(q, opts[+b.dataset.k], follow, b)));
      enter();
      cur = { q, follow };
      if (timed) { $('timerwrap').hidden = false; left = 30; draw(); startTick(); }
    };

    const answer = (q, a, follow, btn) => {
      if (locked) return; locked = true; stopTimer();
      const best = q.a.reduce((x, y) => sum(y) > sum(x) ? y : x);
      const pts = a ? sum(a) : 0;
      log.push({ q: q.q, a, best, follow, max: sum(best), dims: a ? a.s : [0, 0, 0, 0], maxDims: [0, 1, 2, 3].map(d => Math.max(...q.a.map(x => x.s[d]))) });
      const k = !a ? 'lo' : pts >= 6 ? 'hi' : pts >= 4 ? 'mid' : 'lo';
      face(k);
      $('react').textContent = a ? pickR(REACT[k]) : 'Dlouhé ticho… Personalista se podívá na hodinky.';
      if (btn) { btn.classList.add('picked'); main.querySelectorAll('.g-opt').forEach(b => { b.disabled = true; if (b !== btn) b.classList.add('dim'); }); }
      else main.querySelectorAll('.g-opt').forEach(b => { b.disabled = true; b.classList.add('dim'); });
      if (!follow) asked++;
      dots();
      setTimeout(() => {
        if (a && a.f) ask(a.f, true);
        else if (queue.length) ask(queue.shift(), false);
        else end();
      }, reduce ? 600 : 1500);
    };

    const end = () => {
      stopTimer(); $('timerwrap').hidden = true;
      const got = log.reduce((x, l) => x + (l.a ? sum(l.a) : 0), 0), max = log.reduce((x, l) => x + l.max, 0);
      const pct = Math.round(got / max * 100);
      const dimPct = [0, 1, 2, 3].map(d => { const m = log.reduce((x, l) => x + l.maxDims[d], 0); return Math.round(log.reduce((x, l) => x + l.dims[d], 0) / (m || 1) * 100); });
      const weak = dimPct.indexOf(Math.min(...dimPct));
      const hits = log.filter(l => l.a === l.best).length;
      const [v, h, t] = pct >= 88 ? ['hi', 'Nabídka! Bereme vás.', 'Tohle by prošlo. Jenže ve hře jsi odpovědi vybíral, na pohovoru je musíš vymyslet, ve stresu a vlastními slovy.']
        : pct >= 70 ? ['mid', 'Zveme vás do druhého kola.', 'Solidní výkon, ale pár odpovědí ti vzalo body. Ve druhém kole bývá konkurence těsná.']
        : ['lo', 'Děkujeme, ozveme se.', 'Tahle věta většinou znamená ne. Dobrá zpráva: přesně tyhle chyby se dají natrénovat.'];
      face(v); $('react').textContent = v === 'hi' ? 'Personalista ti podává ruku.' : v === 'mid' ? 'Personalista: „Ozveme se vám do týdne.“' : 'Personalista zavírá složku.';
      $('dots').innerHTML = log.filter(l => !l.follow).map((l, i) => '<span class="on"></span>').join('');
      const rows = log.map((l, i) => `<details class="g-rev ${l.a === l.best ? 'ok' : ''}"><summary><span class="g-mark">${l.a === l.best ? '✓' : '✗'}</span><span>${l.follow ? 'Doplňující: ' : ''}„${esc(l.q)}“</span><b>${l.a ? sum(l.a) : 0}/${l.max}</b></summary>
        <div><p><b>Tvoje odpověď:</b> ${l.a ? esc(l.a.t) : '<i>Nestihl jsi odpovědět.</i>'}</p>${l.a ? `<p class="muted">${esc(l.a.e)}</p>` : ''}
        ${l.a !== l.best ? `<p><b>Nejlepší odpověď:</b> ${esc(l.best.t)}</p><p class="muted">${esc(l.best.e)}</p>` : ''}</div></details>`).join('');
      main.innerHTML = `<div class="g-end"><span class="g-step">${esc(tr.role)}</span><div class="big">${pct} %</div><h3>${h}</h3>
        <p class="muted">${t} Nejlepší odpověď jsi trefil ${hits}× z ${log.length}.</p></div>
        <div class="g-dims">${dimPct.map((p, d) => `<div><span>${DIM[d]}</span><div class="g-bar"><i style="width:${p}%"></i></div><b>${p} %</b></div>`).join('')}</div>
        <p class="g-tip"><b>Na čem zapracovat: ${DIM[weak].toLowerCase()}.</b> ${TIP[weak]}</p>
        <h4 class="g-revh">Rozbor odpovědí</h4><div class="g-revs">${rows}</div>
        <div class="btns" style="justify-content:center"><a class="btn btn-primary" href="${contactBase.replace(/\/$/, '')}${contactBase.endsWith('index.html') ? '' : '/'}#objednat-nanecisto">Natrénovat to naostro s Nelou →</a><button class="btn btn-ghost" data-again>Jiný pohovor</button></div>`;
      main.querySelector('[data-again]').addEventListener('click', intro);
      enter();
      if (!reduce && window.gsap) {
        gsap.from(main.querySelectorAll('.g-bar i'), { width: 0, duration: 1, stagger: .1, ease: 'power3.out' });
        if (v === 'hi') {
          const cols = ['#6cd8d7', '#5cb6b5', '#e8492a', '#ffb347', '#336564'];
          for (let k = 0; k < 70; k++) {
            const c = document.createElement('span'); c.className = 'confetti'; c.style.background = cols[k % 5]; c.style.left = '50%'; c.style.top = '18%'; main.appendChild(c);
            gsap.to(c, { x: gsap.utils.random(-320, 320), y: gsap.utils.random(-120, 360), rotation: gsap.utils.random(-540, 540), opacity: 0, duration: gsap.utils.random(1.2, 2.2), ease: 'power3.out', onComplete: () => c.remove() });
          }
        }
      }
    };

    root.addEventListener('keydown', e => {
      if (['1', '2', '3', '4'].includes(e.key)) { const b = main.querySelectorAll('.g-opt')[+e.key - 1]; if (b && !b.disabled) { e.preventDefault(); b.click(); } }
    });
    /* časovač běží jen když je hra vidět */
    new IntersectionObserver(es => es.forEach(en => {
      if (!en.isIntersecting && tick) { stopTimer(); $('secs').textContent = 'pauza'; }
      else if (en.isIntersecting && !tick && timed && !locked && cur && main.querySelector('.g-opt:not([disabled])')) { draw(); startTick(); }
    }), { threshold: .3 }).observe(root);
    intro();
  });

  /* galerie ukázek aplikace: šipky a klávesy */
  document.querySelectorAll('.gallery').forEach(g => {
    const s = g.querySelector('.devices');
    const go = d => { const it = s.querySelector('.devwrap'); s.scrollBy({ left: d * ((it ? it.offsetWidth : 240) + 24), behavior: 'smooth' }); };
    g.querySelectorAll('.gbtn').forEach(b => b.addEventListener('click', () => go(+b.dataset.dir)));
    s.addEventListener('keydown', e => { if (e.key === 'ArrowRight') { e.preventDefault(); go(1); } if (e.key === 'ArrowLeft') { e.preventDefault(); go(-1); } });
  });

  /* TiltedCard (React Bits) – jemné naklonění karet služeb */
  if (!reduce && window.gsap && matchMedia('(hover:hover)').matches) document.querySelectorAll('.feat .card, .mini .card').forEach(c => {
    gsap.set(c, { transformPerspective: 900 });
    const rx = gsap.quickTo(c, 'rotationX', { duration: .5, ease: 'power3' }), ry = gsap.quickTo(c, 'rotationY', { duration: .5, ease: 'power3' });
    c.addEventListener('pointermove', e => { const r = c.getBoundingClientRect(); ry(((e.clientX - r.left) / r.width - .5) * 8); rx(-((e.clientY - r.top) / r.height - .5) * 8); });
    c.addEventListener('pointerleave', () => { rx(0); ry(0); });
  });
}
