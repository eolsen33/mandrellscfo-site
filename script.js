/* =====================================================
   Mandrell's CFO — site interactions
   ===================================================== */

(function () {
  'use strict';

  document.documentElement.classList.add('js');

  // Google Analytics 4 (client's property, ID from Shane 2026-12-14). Loaded from
  // here because the CSP blocks inline scripts. Live domain only, so the preview
  // host and local checks never land in the client's stats. The Google hosts are
  // allowed in the CSP in .htaccess; change one, change the other.
  var GA_ID = 'G-X8QWB41BBZ';
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { window.dataLayer.push(arguments); };
  if (/^(www\.)?mandrellscfo\.com$/.test(location.hostname)) {
    var ga = document.createElement('script');
    ga.async = true;
    ga.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID;
    document.head.appendChild(ga);
    window.gtag('js', new Date());
    window.gtag('config', GA_ID);
  }

  // Form delivery — Formsubmit today, Web3Forms once the client's key arrives.
  const FORM = { endpoint: "https://formsubmit.co/ajax/cfo@mandrells.com", web3formsKey: "" }; // when the Web3Forms key arrives: set web3formsKey and the endpoint switches automatically

  // POSTs a form as JSON. Resolves only on a confirmed delivery — Formsubmit
  // answers 200 even when it drops a message, so the body is what counts.
  function sendForm(form) {
    var data = {};
    new FormData(form).forEach(function (value, key) {
      data[key] = key in data ? data[key] + ', ' + value : value;
    });
    if (data._subject) data.subject = data._subject;
    var url = FORM.endpoint;
    if (FORM.web3formsKey) {
      url = 'https://api.web3forms.com/submit';
      data.access_key = FORM.web3formsKey;
      Object.keys(data).forEach(function (key) { if (key.charAt(0) === '_') delete data[key]; });
    }
    var httpOk = false;
    return fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
      body: JSON.stringify(data)
    })
      .then(function (res) {
        httpOk = res.ok;
        return res.json().catch(function () { return {}; });
      })
      .then(function (out) {
        if (!httpOk || !(out.success === true || out.success === 'true')) {
          throw new Error(out.message || 'Form submission failed');
        }
        return out;
      });
  }

  /* ----- Year ----- */
  document.querySelectorAll('#year').forEach(function (el) {
    el.textContent = new Date().getFullYear();
  });

  /* ----- Sticky nav border on scroll ----- */
  const nav = document.getElementById('nav');
  if (nav) {
    const onScroll = function () {
      if (window.scrollY > 12) nav.classList.add('scrolled');
      else nav.classList.remove('scrolled');
    };
    document.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  /* ----- Mobile menu ----- */
  const menuBtn = document.getElementById('menuBtn');
  const navLinks = document.getElementById('navLinks');
  if (menuBtn && navLinks) {
    menuBtn.addEventListener('click', function () {
      const open = navLinks.classList.toggle('open');
      menuBtn.classList.toggle('open', open);
      menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    navLinks.querySelectorAll('a').forEach(function (a) {
      a.addEventListener('click', function () {
        navLinks.classList.remove('open');
        menuBtn.classList.remove('open');
        menuBtn.setAttribute('aria-expanded', 'false');
      });
    });
  }

  /* ----- Reveal on scroll ----- */
  const revealTargets = document.querySelectorAll('.reveal, .reveal-stagger');
  if ('IntersectionObserver' in window && revealTargets.length) {
    const obs = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add('in');
            obs.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: '0px 0px -40px 0px' }
    );
    revealTargets.forEach(function (el) { obs.observe(el); });
  } else {
    revealTargets.forEach(function (el) { el.classList.add('in'); });
  }

  /* ----- Section folds: the "Expand" line eases the body open -----
     <details class="fold"> in sections 01, 02, 03, 06 and 07 (02 and 03 on phones only). Native toggling snaps,
     so the click is taken over: the .fold-body height is animated both ways
     and [open] is only dropped once the body has folded shut. A click
     mid-flight reverses from wherever the body is. Reduced motion (or no
     Web Animations) keeps the native toggle. */
  const reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.querySelectorAll('details.fold').forEach(function (fold) {
    const summary = fold.querySelector('summary');
    const body = fold.querySelector('.fold-body');
    if (!summary || !body || reduceMotion || !body.animate) return;
    let anim = null;

    summary.addEventListener('click', function (e) {
      e.preventDefault();
      const opening = !fold.open || fold.classList.contains('is-closing');
      const from = fold.open ? body.getBoundingClientRect().height : 0;
      if (anim) { anim.onfinish = null; anim.cancel(); }

      if (opening) {
        fold.classList.remove('is-closing');
        fold.open = true;
      } else {
        fold.classList.add('is-closing');
      }
      const to = opening ? body.scrollHeight : 0;
      const frames = { height: [from + 'px', to + 'px'] };
      if (!opening) frames.opacity = [1, 0];

      anim = body.animate(frames, {
        duration: opening ? Math.min(900, 420 + to * 0.35) : Math.min(650, 320 + from * 0.25),
        easing: 'cubic-bezier(0.22, 1, 0.36, 1)',
        fill: opening ? 'none' : 'forwards'
      });
      anim.onfinish = function () {
        if (!opening) {
          fold.open = false;
          fold.classList.remove('is-closing');
        }
        anim.cancel();
        anim = null;
      };
    });
  });

  /* ----- Folds that only fold on phones (sections 02 and 03) -----
     Above 720px these sit open with no Expand line; on phones they behave
     like the other folds. Without JS they are plain <details> everywhere. */
  (function () {
    const folds = document.querySelectorAll('details.fold[data-desktop-open]');
    if (!folds.length || !window.matchMedia) return;
    const wide = window.matchMedia('(min-width: 721px)');
    function apply() {
      folds.forEach(function (fold) {
        fold.classList.remove('is-closing');
        fold.open = wide.matches;
        fold.classList.toggle('is-static', wide.matches);
      });
    }
    if (wide.addEventListener) wide.addEventListener('change', apply);
    else if (wide.addListener) wide.addListener(apply);
    apply();
  })();

  /* ----- Nav: underline the section being read -----
     Homepage only. The link whose section crosses a line about a third of
     the way down the screen gets .is-current; between linked sections
     (hero, 08, FAQ, contact) nothing is marked. Sub-pages carry the mark
     in their HTML. */
  (function () {
    if (!navLinks) return;
    const pairs = [];
    navLinks.querySelectorAll('a[href^="#"]').forEach(function (a) {
      const id = a.getAttribute('href').slice(1);
      const sec = id && document.getElementById(id);
      if (sec && sec.classList.contains('section')) pairs.push({ link: a, sec: sec });
    });
    if (!pairs.length) return;
    let current = null;
    let queued = false;
    function update() {
      queued = false;
      const line = 72 + (window.innerHeight - 72) * 0.33;
      let hit = null;
      pairs.forEach(function (p) {
        const r = p.sec.getBoundingClientRect();
        if (r.top <= line && r.bottom > line) hit = p.link;
      });
      if (hit === current) return;
      if (current) { current.classList.remove('is-current'); current.removeAttribute('aria-current'); }
      if (hit) { hit.classList.add('is-current'); hit.setAttribute('aria-current', 'true'); }
      current = hit;
    }
    function queue() {
      if (!queued) { queued = true; window.requestAnimationFrame(update); }
    }
    window.addEventListener('scroll', queue, { passive: true });
    window.addEventListener('resize', queue);
    document.addEventListener('toggle', queue, true);
    update();
  })();

  /* ----- Back to top (phones; CSS hides it above 720px) ----- */
  (function () {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'to-top';
    btn.setAttribute('aria-label', 'Return to top');
    btn.innerHTML = '<svg viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 15V3M3.5 8.5 9 3l5.5 5.5"/></svg>';
    document.body.appendChild(btn);
    let ticking = false;
    function update() {
      ticking = false;
      btn.classList.toggle('show', window.scrollY > window.innerHeight * 0.9);
    }
    window.addEventListener('scroll', function () {
      if (!ticking) { ticking = true; window.requestAnimationFrame(update); }
    }, { passive: true });
    btn.addEventListener('click', function () {
      window.scrollTo({ top: 0, behavior: reduceMotion ? 'auto' : 'smooth' });
    });
    update();
  })();

  /* ----- Plate heroes: photo first, then the headline -----
     Each photographed section opens with a .plate-hero. The observer adds
     .in once the frame is a quarter in view; CSS stages the print, then the
     headline. An in-page link to a section that is off screen re-arms its
     hero so the sequence plays again on arrival. */
  const heroes = document.querySelectorAll('.plate-hero');
  if (heroes.length) {
    const hasIO = 'IntersectionObserver' in window;
    const heroObs = hasIO
      ? new IntersectionObserver(
          function (entries) {
            entries.forEach(function (entry) {
              if (entry.isIntersecting) {
                entry.target.classList.add('in');
                heroObs.unobserve(entry.target);
              }
            });
          },
          { threshold: 0.25, rootMargin: '0px 0px -10% 0px' }
        )
      : null;

    heroes.forEach(function (h) {
      if (heroObs) heroObs.observe(h); else h.classList.add('in');
    });

    function heroFor(hash) {
      if (!hash || hash.length < 2) return null;
      let target = null;
      try { target = document.querySelector(hash); } catch (e) { return null; }
      return target ? target.querySelector('.plate-hero') : null;
    }

    function mostlyVisible(el) {
      const r = el.getBoundingClientRect();
      const vh = window.innerHeight || document.documentElement.clientHeight;
      return r.top < vh * 0.6 && r.bottom > vh * 0.4;
    }

    function rearm(hero) {
      if (!heroObs || !hero || mostlyVisible(hero)) return;
      hero.classList.remove('in');
      void hero.offsetWidth;
      heroObs.observe(hero);
    }

    document.querySelectorAll('a[href^="#"]').forEach(function (a) {
      a.addEventListener('click', function () { rearm(heroFor(a.getAttribute('href'))); });
    });
    window.addEventListener('hashchange', function () { rearm(heroFor(location.hash)); });
  }

  /* =====================================================
     INTAKE FORM
     ===================================================== */

  const form = document.getElementById('intakeForm');
  if (!form) return;

  const submitBtn = document.getElementById('submitBtn');
  const formStatus = document.getElementById('formStatus');
  const successCard = document.getElementById('successCard');
  const intakeGrid = document.getElementById('intakeGrid');
  const verifyInput = document.getElementById('verifyAnswer');
  const honeypot = document.getElementById('company_url');

  // Time-trap: record when form first becomes interactive
  const startedAt = Date.now();
  const MIN_DURATION_MS = 4000; // bots fill instantly; humans take longer

  /* --- Enable submit only after: verify passes, min time elapsed, no honeypot --- */
  function setStatus(msg, kind) {
    if (!formStatus) return;
    formStatus.textContent = msg || '';
    formStatus.classList.remove('error', 'success');
    if (kind) formStatus.classList.add(kind);
    formStatus.style.display = msg ? 'block' : 'none';
  }

  function verifyOk() {
    if (!verifyInput) return true;
    const expected = (verifyInput.dataset.verify || '').trim().toLowerCase();
    const given = (verifyInput.value || '').trim().toLowerCase();
    if (!expected) return true;
    // Accept "receivable" or "receivables" — generous
    return given.length > 0 && (given === expected || given === expected + 's');
  }

  function updateSubmitState() {
    if (!submitBtn) return;
    const ok = verifyOk();
    submitBtn.disabled = !ok;
    if (ok) setStatus('', '');
  }

  if (verifyInput) {
    verifyInput.addEventListener('input', updateSubmitState);
    verifyInput.addEventListener('blur', function () {
      if (!verifyOk() && verifyInput.value.trim().length > 0) {
        setStatus('Not quite — AR is short for Accounts Receivable.', 'error');
      }
    });
  } else {
    if (submitBtn) submitBtn.disabled = false;
  }

  /* --- Phone formatting (US-friendly) --- */
  const phoneField = document.getElementById('phone');
  if (phoneField) {
    phoneField.addEventListener('input', function () {
      let v = phoneField.value.replace(/\D/g, '').slice(0, 10);
      if (v.length >= 7) {
        phoneField.value = '(' + v.slice(0, 3) + ') ' + v.slice(3, 6) + '-' + v.slice(6);
      } else if (v.length >= 4) {
        phoneField.value = '(' + v.slice(0, 3) + ') ' + v.slice(3);
      } else if (v.length > 0) {
        phoneField.value = '(' + v;
      }
    });
  }

  /* --- Lightweight client-side required check --- */
  function validateRequired() {
    let firstInvalid = null;
    const required = form.querySelectorAll('[required]');
    required.forEach(function (field) {
      const val = (field.type === 'radio')
        ? form.querySelector('input[name="' + field.name + '"]:checked')
        : (field.value || '').trim();
      const empty = !val;
      field.style.borderColor = empty ? '#a83232' : '';
      if (empty && !firstInvalid) firstInvalid = field;
    });
    return firstInvalid;
  }

  /* --- Submit handling --- */
  form.addEventListener('submit', function (e) {
    e.preventDefault();

    // Honeypot triggered: silently "succeed" without sending
    if (honeypot && honeypot.value) {
      showSuccess();
      return;
    }

    // Time-trap
    const elapsed = Date.now() - startedAt;
    if (elapsed < MIN_DURATION_MS) {
      setStatus('Take a moment to review — please try again.', 'error');
      return;
    }

    // Verify
    if (!verifyOk()) {
      setStatus('Please answer the verification question to continue.', 'error');
      if (verifyInput) verifyInput.focus();
      return;
    }

    // Required fields
    const bad = validateRequired();
    if (bad) {
      setStatus('A few fields still need an answer.', 'error');
      bad.focus();
      bad.scrollIntoView({ behavior: 'smooth', block: 'center' });
      return;
    }

    // All clear — sendForm() confirms delivery (Formsubmit AJAX today,
    // Web3Forms once FORM.web3formsKey is set). No JS = native POST to action=.
    submitBtn.disabled = true;
    submitBtn.innerHTML = 'Sending… <span class="arrow">→</span>';
    setStatus('Submitting your intake…', 'success');

    sendForm(form)
      .then(function () {
        showSuccess();
      })
      .catch(function () {
        setStatus('Something went wrong. Please email cfo@mandrells.com directly or call (352) 248-0518.', 'error');
        submitBtn.disabled = false;
        submitBtn.innerHTML = 'Submit intake <span class="arrow">→</span>';
      });
  });

  function showSuccess() {
    window.gtag('event', 'generate_lead', { form: 'intake' });
    if (successCard && intakeGrid) {
      intakeGrid.style.display = 'none';
      successCard.classList.add('visible');
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }
  }

  // Initial state
  updateSubmitState();
})();
