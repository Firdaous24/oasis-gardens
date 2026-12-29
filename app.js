/* =========================================================
   Oasis Gardens — site behaviour (vanilla JS, no libraries)
   Timings follow the reference design: header turns solid after
   40px of scroll, reveals fire at 15% visibility (once), counters
   run for 1.6s, the reviews carousel slides in 0.5s and advances
   every 3.5s. Everything respects prefers-reduced-motion.
   ========================================================= */
(() => {
  'use strict';

  const root = document.documentElement;
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const prefersReduced = () => reducedMotion.matches;

  /* ---------- Sticky header, back-to-top, scroll progress ---------- */
  const header = document.getElementById('site-header');
  const backToTop = document.getElementById('back-to-top');
  const progressBar = document.querySelector('.scroll-progress-bar');
  const progressLeaf = document.querySelector('.scroll-progress-leaf');
  let scrollQueued = false;

  function updateOnScroll() {
    scrollQueued = false;
    const y = window.scrollY;
    if (header) header.classList.toggle('scrolled', y > 40);
    if (backToTop) backToTop.classList.toggle('visible', y > 480);
    if (progressBar && progressLeaf) {
      const max = root.scrollHeight - window.innerHeight;
      const pct = max > 0 ? Math.min(y / max, 1) : 0;
      progressBar.style.transform = `scaleX(${pct})`;
      progressLeaf.style.transform = `translateX(${(pct * root.clientWidth).toFixed(1)}px)`;
    }
  }
  function queueScrollUpdate() {
    if (!scrollQueued) { scrollQueued = true; requestAnimationFrame(updateOnScroll); }
  }
  window.addEventListener('scroll', queueScrollUpdate, { passive: true });
  window.addEventListener('resize', queueScrollUpdate);
  updateOnScroll();

  if (backToTop) {
    backToTop.addEventListener('click', () => {
      window.scrollTo({ top: 0, behavior: prefersReduced() ? 'auto' : 'smooth' });
      const logo = document.querySelector('.site-header .logo');
      if (logo) logo.focus({ preventScroll: true });
    });
  }

  /* ---------- Netlify "Powered by Netlify" badge (free plan): keep our floating controls clear ---------- */
  function makeRoomForNetlifyBadge() {
    const badge = document.getElementById('nl-badge-frame');
    if (!badge) return false;
    root.style.setProperty('--nf-badge-h', `${Math.ceil(badge.getBoundingClientRect().height) || 64}px`);
    root.classList.add('has-nf-badge');
    return true;
  }
  if (!makeRoomForNetlifyBadge() && 'MutationObserver' in window) {
    const badgeWatch = new MutationObserver(() => { if (makeRoomForNetlifyBadge()) badgeWatch.disconnect(); });
    badgeWatch.observe(document.body, { childList: true, subtree: true });
    setTimeout(() => badgeWatch.disconnect(), 15000);
  }

  /* ---------- Mobile menu (off-canvas panel below 1040px) ---------- */
  const hamburger = document.getElementById('hamburger');
  const mainNav = document.getElementById('main-nav');

  function setMenu(open, returnFocus) {
    mainNav.classList.toggle('open', open);
    hamburger.setAttribute('aria-expanded', String(open));
    hamburger.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    if (!open && returnFocus) hamburger.focus();
  }

  if (hamburger && mainNav) {
    hamburger.addEventListener('click', () => setMenu(hamburger.getAttribute('aria-expanded') !== 'true'));
    mainNav.querySelectorAll('a').forEach((link) => link.addEventListener('click', () => setMenu(false)));
    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && mainNav.classList.contains('open')) setMenu(false, true);
    });
    window.matchMedia('(min-width: 1041px)').addEventListener('change', (event) => {
      if (event.matches) setMenu(false);
    });
  }

  /* ---------- Scroll reveals (staggered inside [data-stagger] groups) ---------- */
  const revealEls = document.querySelectorAll('.reveal');

  function revealBatch(elements) {
    const groups = new Map();
    elements.forEach((el) => {
      const group = el.parentElement && el.parentElement.hasAttribute('data-stagger') ? el.parentElement : null;
      if (!group) { el.classList.add('visible'); return; }
      if (!groups.has(group)) groups.set(group, []);
      groups.get(group).push(el);
    });
    groups.forEach((items, group) => {
      const step = parseFloat(group.dataset.stagger) || 0.1;
      items.sort((a, b) => (a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING ? -1 : 1));
      items.forEach((el, i) => {
        el.style.setProperty('--reveal-delay', `${(0.05 + i * step).toFixed(2)}s`);
        el.classList.add('visible');
      });
    });
  }

  if (prefersReduced() || !('IntersectionObserver' in window)) {
    revealEls.forEach((el) => el.classList.add('visible'));
  } else {
    const revealObserver = new IntersectionObserver((entries, observer) => {
      // Also reveal anything already scrolled past, so a late first callback never leaves content hidden.
      const shown = entries
        .filter((entry) => entry.isIntersecting || entry.boundingClientRect.bottom < 0)
        .map((entry) => entry.target);
      shown.forEach((el) => observer.unobserve(el));
      if (shown.length) revealBatch(shown);
    }, { threshold: 0.15 });
    revealEls.forEach((el) => revealObserver.observe(el));
  }

  /* ---------- Counters (hero on load, stats when scrolled into view) ---------- */
  const formatNumber = (n) => n.toLocaleString('en-US');
  const easeOutCubic = (t) => 1 - Math.pow(1 - t, 3);

  function runCounter(el, ease) {
    const target = parseInt(el.dataset.count, 10);
    const suffix = el.dataset.suffix || ''; // like the reference, the hero "+" appears once counting ends
    if (Number.isNaN(target)) return;
    if (prefersReduced()) { el.textContent = formatNumber(target) + suffix; return; }
    let start = null;
    const duration = 1600;
    const step = (now) => {
      if (start === null) start = now;
      const t = Math.min((now - start) / duration, 1);
      el.textContent = formatNumber(Math.floor(ease(t) * target));
      if (t < 1) requestAnimationFrame(step);
      else el.textContent = formatNumber(target) + suffix;
    };
    requestAnimationFrame(step);
  }

  document.querySelectorAll('[data-count-hero]').forEach((el) => {
    if (!prefersReduced()) el.textContent = '0';
    runCounter(el, (t) => t); // the reference hero counter is linear
  });

  const statCounters = document.querySelectorAll('[data-count]:not([data-count-hero])');
  if (statCounters.length) {
    if (prefersReduced() || !('IntersectionObserver' in window)) {
      statCounters.forEach((el) => { el.textContent = formatNumber(parseInt(el.dataset.count, 10)); });
    } else {
      statCounters.forEach((el) => { el.textContent = '0'; });
      const counterObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          observer.unobserve(entry.target);
          runCounter(entry.target, easeOutCubic);
        });
      }, { threshold: 0.5 });
      statCounters.forEach((el) => counterObserver.observe(el));
    }
  }

  /* ---------- FAQ accordion (one item open at a time) ---------- */
  document.querySelectorAll('[data-faq]').forEach((list) => {
    const items = [...list.querySelectorAll('.faq-item')];
    const close = (item) => {
      item.classList.remove('open');
      item.querySelector('.faq-question').setAttribute('aria-expanded', 'false');
      item.querySelector('.faq-answer').style.maxHeight = '';
    };
    items.forEach((item) => {
      const question = item.querySelector('.faq-question');
      const answer = item.querySelector('.faq-answer');
      question.addEventListener('click', () => {
        const wasOpen = item.classList.contains('open');
        items.forEach(close);
        if (!wasOpen) {
          item.classList.add('open');
          question.setAttribute('aria-expanded', 'true');
          answer.style.maxHeight = `${answer.scrollHeight}px`;
        }
      });
    });
  });
  window.addEventListener('resize', () => {
    document.querySelectorAll('.faq-item.open .faq-answer').forEach((answer) => {
      answer.style.maxHeight = `${answer.scrollHeight}px`;
    });
  });

  /* ---------- Reviews carousel: 3 / 2 / 1 per view, loops, autoplay ---------- */
  document.querySelectorAll('[data-carousel]').forEach((wrap) => {
    const track = wrap.querySelector('[data-carousel-track]');
    const cards = [...track.children];
    const prev = wrap.querySelector('[data-carousel-prev]');
    const next = wrap.querySelector('[data-carousel-next]');
    const pauseButton = wrap.parentElement.querySelector('[data-carousel-pause]');
    let index = 0;
    let timer = null;
    let userPaused = false;
    let inView = false;

    const perView = () => (window.innerWidth <= 640 ? 1 : window.innerWidth <= 1024 ? 2 : 3);
    const maxIndex = () => Math.max(cards.length - perView(), 0);

    function render() {
      const gap = parseFloat(getComputedStyle(track).columnGap) || 0;
      track.style.transform = `translateX(${-index * (cards[0].offsetWidth + gap)}px)`;
      const count = perView();
      cards.forEach((card, i) => card.setAttribute('aria-hidden', String(i < index || i >= index + count)));
    }
    function go(target) {
      const last = maxIndex();
      index = target < 0 ? last : target > last ? 0 : target;
      render();
    }
    function stop() { clearInterval(timer); timer = null; }
    function start() {
      stop();
      if (!userPaused && inView && !prefersReduced() && !document.hidden) timer = setInterval(() => go(index + 1), 3500);
    }

    prev.addEventListener('click', () => { go(index - 1); start(); });
    next.addEventListener('click', () => { go(index + 1); start(); });
    wrap.addEventListener('mouseenter', stop);
    wrap.addEventListener('mouseleave', start);
    wrap.addEventListener('focusin', stop);
    wrap.addEventListener('focusout', (event) => { if (!wrap.contains(event.relatedTarget)) start(); });
    document.addEventListener('visibilitychange', start);
    window.addEventListener('resize', () => go(Math.min(index, maxIndex())));

    let touchX = null;
    track.addEventListener('touchstart', (event) => { touchX = event.touches[0].clientX; }, { passive: true });
    track.addEventListener('touchend', (event) => {
      if (touchX === null) return;
      const dx = event.changedTouches[0].clientX - touchX;
      if (Math.abs(dx) > 40) { go(index + (dx < 0 ? 1 : -1)); start(); }
      touchX = null;
    }, { passive: true });

    if (pauseButton) {
      if (prefersReduced()) pauseButton.hidden = true;
      pauseButton.addEventListener('click', () => {
        userPaused = !userPaused;
        pauseButton.setAttribute('aria-pressed', String(userPaused));
        pauseButton.querySelector('span').textContent = userPaused ? 'Resume autoplay' : 'Pause autoplay';
        start();
      });
    }

    if ('IntersectionObserver' in window) {
      new IntersectionObserver((entries) => {
        inView = entries[0].isIntersecting;
        start();
      }, { threshold: 0.3 }).observe(wrap);
    } else {
      inView = true;
    }
    go(0);
    start();
  });

  /* ---------- 3D tilt on service and review cards (mouse only) ---------- */
  if (window.matchMedia('(hover: hover) and (pointer: fine)').matches && !prefersReduced()) {
    document.querySelectorAll('.service-card, .review-card').forEach((card) => {
      card.addEventListener('mouseenter', () => card.classList.add('is-tilting'));
      card.addEventListener('mousemove', (event) => {
        const rect = card.getBoundingClientRect();
        const x = (event.clientX - rect.left) / rect.width - 0.5;
        const y = (event.clientY - rect.top) / rect.height - 0.5;
        card.style.setProperty('--ry', `${(x * 12).toFixed(2)}deg`); // up to ±6deg
        card.style.setProperty('--rx', `${(-y * 12).toFixed(2)}deg`);
      });
      card.addEventListener('mouseleave', () => {
        card.style.setProperty('--rx', '0deg');
        card.style.setProperty('--ry', '0deg');
        setTimeout(() => { if (!card.matches(':hover')) card.classList.remove('is-tilting'); }, 300);
      });
    });
  }

  /* ---------- Background videos: wide screens only, never with reduced motion ---------- */
  function canPlayVideo() {
    const saveData = navigator.connection && navigator.connection.saveData;
    return window.matchMedia('(min-width: 768px)').matches && !prefersReduced() && !saveData;
  }
  function loadVideo(video) {
    if (video.dataset.loaded) return;
    video.dataset.loaded = '1';
    [['srcWebm', 'video/webm'], ['srcMp4', 'video/mp4']].forEach(([key, type]) => {
      if (!video.dataset[key]) return;
      const source = document.createElement('source');
      source.src = video.dataset[key];
      source.type = type;
      video.appendChild(source);
    });
    video.addEventListener('playing', () => video.classList.add('is-playing'), { once: true });
    video.load();
    const playing = video.play();
    if (playing && playing.catch) playing.catch(() => {});
  }
  function initVideos() {
    const videos = document.querySelectorAll('video.hero-video, video.lazy-video');
    if (!videos.length || !canPlayVideo() || !('IntersectionObserver' in window)) return;
    const videoObserver = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        const video = entry.target;
        if (entry.isIntersecting) {
          loadVideo(video);
          const playing = video.play();
          if (playing && playing.catch) playing.catch(() => {});
        } else if (video.dataset.loaded) {
          video.pause();
        }
      });
    }, { rootMargin: '200px' });
    videos.forEach((video) => videoObserver.observe(video));
  }
  if (document.readyState === 'complete') initVideos();
  else window.addEventListener('load', () => setTimeout(initVideos, 150), { once: true });

  /* ---------- Gallery lightbox ---------- */
  const lightbox = document.getElementById('lightbox');
  if (lightbox && typeof lightbox.showModal === 'function') {
    const image = lightbox.querySelector('img');
    const caption = lightbox.querySelector('.lightbox-caption');
    let opener = null;
    document.querySelectorAll('[data-gallery]').forEach((button) => {
      button.addEventListener('click', () => {
        const thumb = button.querySelector('img');
        image.src = button.dataset.full || thumb.currentSrc || thumb.src;
        image.alt = thumb.alt;
        caption.textContent = thumb.alt;
        opener = button;
        lightbox.showModal();
      });
    });
    lightbox.querySelector('[data-lightbox-close]').addEventListener('click', () => lightbox.close());
    lightbox.addEventListener('click', (event) => { if (event.target === lightbox) lightbox.close(); });
    lightbox.addEventListener('close', () => { if (opener) opener.focus(); });
  }

  /* ---------- Contact previews: open the matching card from #phone-preview etc. ---------- */
  function openPreviewFromHash() {
    const target = location.hash.length > 1 ? document.getElementById(decodeURIComponent(location.hash.slice(1))) : null;
    if (target && target.matches('#channels details')) target.open = true;
  }
  openPreviewFromHash();
  window.addEventListener('hashchange', openPreviewFromHash);

  document.querySelectorAll('[data-year]').forEach((el) => { el.textContent = String(new Date().getFullYear()); });

  /* =========================================================
     FORMS — validation, success state and the endpoint hook
     ========================================================= */

  /* ===== FORM ENDPOINT: where submissions go =====
     1. Forms marked data-netlify="true" (quote + contact, see FORMS in build.py) are posted
        to Netlify Forms, url-encoded, including the hidden form-name and bot-field honeypot.
     2. Other forms use FORM_ENDPOINT when it is set, POSTed as JSON
        ({ form: 'quote' | 'contact' | 'newsletter', ...fields }), e.g.
          Formspree:  const FORM_ENDPOINT = 'https://formspree.io/f/your-form-id';
          Your API:   const FORM_ENDPOINT = '/api/enquiries';
     3. Otherwise (every form while FORMS = None in build.py) a valid submission only shows a preview. */
  const FORM_ENDPOINT = null;
  const SENT_MESSAGE = 'Thanks! Your message has been sent.';

  async function sendForm(form, kind, data) {
    // Netlify removes data-netlify from the served HTML, so check our own marker and form-name.
    if (form.dataset.submit === 'netlify' || form.querySelector('input[name="form-name"]')) {
      const response = await fetch('/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: new URLSearchParams(new FormData(form)).toString(),
      });
      return { ok: response.ok, demo: false };
    }
    if (!FORM_ENDPOINT) return { ok: true, demo: true };
    const response = await fetch(FORM_ENDPOINT, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ form: kind, ...data }),
    });
    return { ok: response.ok, demo: false };
  }

  const CHECKS = {
    name: (v) => {
      const letters = (v.match(/\p{L}/gu) || []).length;
      return /^\p{L}[\p{L}\s.'’-]*$/u.test(v) && letters >= 2 && v.length <= 60
        ? '' : 'Please enter a valid name (letters only, no numbers or symbols).';
    },
    phone: (v) => {
      const digits = v.replace(/\D/g, '').length;
      return /^\+?[\d\s().-]+$/.test(v) && digits >= 7 && digits <= 15
        ? '' : 'Please enter a phone number with 7 to 15 digits, e.g. 000 000 0000.';
    },
    email: (v) => (/^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$/.test(v) && !v.includes('..')
      ? '' : 'Please enter a valid email address, e.g. name@example.com.'),
    text: (v) => (v.length >= 2 ? '' : 'Please enter at least 2 characters.'),
    message: (v) => (v.length >= 10 ? '' : 'Please add a little more detail (at least 10 characters).'),
    select: () => '',
    date: (v) => {
      const chosen = new Date(`${v}T00:00`);
      const today = new Date();
      today.setHours(0, 0, 0, 0);
      return Number.isNaN(chosen.getTime()) || chosen >= today ? '' : 'Please choose a date from today onwards.';
    },
  };

  function labelText(field) {
    const label = field.labels && field.labels[0];
    return (label ? label.firstChild.textContent : field.name).trim().toLowerCase();
  }

  function setError(field, message) {
    const group = field.closest('.form-group');
    const error = document.getElementById(`${field.id}-error`);
    if (group) group.classList.toggle('error', Boolean(message));
    if (error) error.textContent = message;
    if (message) field.setAttribute('aria-invalid', 'true');
    else field.removeAttribute('aria-invalid');
  }

  function validate(field) {
    const value = field.value.trim();
    let message = '';
    if (!value) {
      if (field.required) {
        message = field.tagName === 'SELECT' ? `Please choose a ${labelText(field)}.` : `Please enter your ${labelText(field)}.`;
      }
    } else {
      message = (CHECKS[field.dataset.rule] || (() => ''))(value);
    }
    setError(field, message);
    return !message;
  }

  function localISODate(d) {
    const pad = (n) => String(n).padStart(2, '0');
    return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
  }

  function successMessage(form, kind, data, demo) {
    const box = form.querySelector('.form-success');
    if (!box) return;
    if (!demo && (kind === 'quote' || kind === 'contact')) {
      box.textContent = SENT_MESSAGE;
      box.hidden = false;
      return;
    }
    const strong = document.createElement('strong');
    let text;
    if (kind === 'quote') {
      const service = form.querySelector('select[name=service]');
      const serviceName = service ? service.options[service.selectedIndex].textContent : data.service;
      strong.textContent = demo ? 'Quote request preview ready' : 'Thank you — your request has been sent';
      text = demo
        ? `Preview: ${serviceName} · ${data.area} · ${data.site} · ${data.date || 'Date to confirm'}. Nothing was sent.`
        : 'We will reply within one working day to confirm the details.';
    } else if (kind === 'contact') {
      strong.textContent = demo ? 'Message preview complete' : 'Thank you — your message has been sent';
      text = demo ? `Thanks, ${data.name}. This is a demo, so nothing was sent.` : 'We will get back to you shortly.';
    } else {
      box.hidden = false;
      return;
    }
    box.replaceChildren(strong, document.createTextNode(text));
    box.hidden = false;
  }

  document.querySelectorAll('form[data-form]').forEach((form) => {
    const kind = form.dataset.form;
    const fields = [...form.querySelectorAll('[data-rule]')];
    const banner = form.querySelector('.form-banner-error');
    const success = form.querySelector('.form-success');
    const submit = form.querySelector('[type=submit]');
    const defaultBanner = banner ? banner.textContent : '';

    // "Get a quote" links on service pages pass ?service=<slug> to preselect it.
    const service = form.querySelector('select[name=service]');
    const requested = new URLSearchParams(location.search).get('service');
    if (service && requested && [...service.options].some((option) => option.value === requested)) {
      service.value = requested;
    }
    form.querySelectorAll('input[type=date]').forEach((input) => { input.min = localISODate(new Date()); });

    fields.forEach((field) => {
      field.addEventListener('blur', () => { if (field.value.trim()) validate(field); });
      field.addEventListener(field.tagName === 'SELECT' ? 'change' : 'input', () => {
        if (field.dataset.rule === 'phone') {
          const cleaned = field.value.replace(/[^\d+\s().-]/g, '');
          if (cleaned !== field.value) field.value = cleaned;
        }
        if (field.getAttribute('aria-invalid') === 'true') validate(field);
        if (success) success.hidden = true;
      });
    });

    form.addEventListener('submit', async (event) => {
      event.preventDefault();
      const firstInvalid = fields.map((field) => (validate(field) ? null : field)).find(Boolean);
      if (firstInvalid) {
        if (banner) { banner.textContent = defaultBanner; banner.hidden = kind === 'newsletter'; }
        firstInvalid.focus();
        return;
      }
      if (banner) banner.hidden = true;
      const data = Object.fromEntries(new FormData(form).entries());
      const submitLabel = submit ? submit.textContent : '';
      if (submit) { submit.disabled = true; submit.textContent = 'Sending…'; }
      try {
        const result = await sendForm(form, kind, data);
        if (!result.ok) throw new Error('Form endpoint returned an error');
        successMessage(form, kind, data, result.demo);
        const preselected = service ? service.value : null;
        form.reset();
        if (service && kind === 'quote' && form.classList.contains('hero-form')) service.value = preselected;
      } catch (error) {
        if (banner) {
          banner.textContent = 'Sorry, something went wrong. Please try again in a moment.';
          banner.hidden = false;
        }
      } finally {
        if (submit) { submit.disabled = false; submit.textContent = submitLabel; }
      }
    });
  });
})();
