/* 共产合作社区官网交互 */
(function () {
  'use strict';

  var gallery = Array.isArray(window.GALLERY) ? window.GALLERY : [];
  var $ = function (sel, ctx) { return (ctx || document).querySelector(sel); };
  var $$ = function (sel, ctx) { return Array.prototype.slice.call((ctx || document).querySelectorAll(sel)); };

  var motionQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
  var reduceMotion = motionQuery.matches;

  function announce(el, message) {
    if (!el) return;
    el.textContent = '';
    window.setTimeout(function () { el.textContent = message; }, 30);
  }

  /* ---------- 页头滚动阴影 ---------- */
  var header = $('#siteHeader');
  var onScroll = function () {
    if (!header) return;
    header.classList.toggle('is-scrolled', window.scrollY > 8);
  };
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* ---------- 移动端菜单 ---------- */
  var menuBtn = $('#menuBtn');
  var nav = $('#nav');
  var menuOpen = false;

  function setMenu(open, restoreFocus) {
    if (!header || !menuBtn || !nav) return;
    menuOpen = !!open;
    header.classList.toggle('nav-open', menuOpen);
    menuBtn.setAttribute('aria-expanded', menuOpen ? 'true' : 'false');
    menuBtn.textContent = menuOpen ? '关闭' : '菜单';
    if (menuOpen) {
      var first = $('a', nav);
      if (first) first.focus();
    } else if (restoreFocus) {
      menuBtn.focus();
    }
  }

  if (menuBtn && nav && header) {
    document.documentElement.classList.add('js-nav');
    menuBtn.addEventListener('click', function () {
      setMenu(!menuOpen, menuOpen);
    });
    $$('a', nav).forEach(function (a) {
      a.addEventListener('click', function () { setMenu(false, false); });
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && menuOpen) {
        e.preventDefault();
        setMenu(false, true);
      }
    });
    window.addEventListener('resize', function () {
      if (window.innerWidth > 900 && menuOpen) setMenu(false, false);
    });
    document.addEventListener('click', function (e) {
      if (!menuOpen) return;
      if (!header.contains(e.target)) setMenu(false, false);
    });
  }

  /* ---------- 滚动显隐 ---------- */
  var reveals = $$('.reveal');
  var revealObserver = null;

  function showReveal(el) {
    el.classList.add('in');
    if (revealObserver) revealObserver.unobserve(el);
  }

  function revealVisible() {
    reveals.forEach(function (el) {
      if (el.classList.contains('in')) return;
      var r = el.getBoundingClientRect();
      if (r.top < window.innerHeight * 0.96 && r.bottom > 0) showReveal(el);
      else if (revealObserver) revealObserver.observe(el);
    });
  }

  function enableReveals() {
    if (reduceMotion || !('IntersectionObserver' in window) || !reveals.length) {
      document.documentElement.classList.remove('reveal-ready');
      reveals.forEach(function (el) { el.classList.add('in'); });
      return;
    }
    document.documentElement.classList.add('reveal-ready');
    revealObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) showReveal(en.target);
      });
    }, { rootMargin: '0px 0px -6% 0px', threshold: 0.08 });
    revealVisible();
    window.addEventListener('load', revealVisible);
  }

  function disableReveals() {
    document.documentElement.classList.remove('reveal-ready');
    reveals.forEach(function (el) { el.classList.add('in'); });
    if (revealObserver) {
      revealObserver.disconnect();
      revealObserver = null;
    }
  }

  enableReveals();

  function syncMotionPreference() {
    reduceMotion = motionQuery.matches;
    if (reduceMotion) {
      disableReveals();
      document.documentElement.classList.add('ticker-paused');
      var pauseBtn = $('#tickerPause');
      if (pauseBtn) {
        pauseBtn.setAttribute('aria-pressed', 'true');
        pauseBtn.textContent = '继续滚动';
      }
    } else if (!revealObserver) {
      enableReveals();
    }
    var stampEl = $('.stamp');
    if (stampEl && reduceMotion) stampEl.classList.remove('is-stamped');
  }

  if (typeof motionQuery.addEventListener === 'function') {
    motionQuery.addEventListener('change', syncMotionPreference);
  } else if (typeof motionQuery.addListener === 'function') {
    motionQuery.addListener(syncMotionPreference);
  }

  /* ---------- 封面盖章 ---------- */
  var stamp = $('.stamp');
  var heroImg = $('.poster-frame img');
  function playStamp() {
    if (!stamp || reduceMotion) return;
    stamp.classList.add('is-stamped');
  }
  if (stamp && heroImg) {
    if (heroImg.complete && heroImg.naturalWidth) playStamp();
    else heroImg.addEventListener('load', playStamp);
  }

  /* ---------- 画廊折叠 ---------- */
  var galleryGrid = $('#galleryGrid');
  var figures = $$('#galleryGrid .shot');
  var toggleBtn = $('#toggleGallery');
  var visibleCount = parseInt((toggleBtn && toggleBtn.getAttribute('data-visible')) || '3', 10) || 3;
  var expanded = false;

  if (galleryGrid && galleryGrid.classList.contains('gallery-preview') && figures.length > visibleCount && toggleBtn) {
    toggleBtn.hidden = false;
    toggleBtn.setAttribute('aria-expanded', 'false');
    toggleBtn.setAttribute('aria-controls', 'galleryGrid');
    toggleBtn.addEventListener('click', function () {
      expanded = !expanded;
      galleryGrid.classList.toggle('is-expanded', expanded);
      toggleBtn.setAttribute('aria-expanded', expanded ? 'true' : 'false');
      var remain = figures.length - visibleCount;
      toggleBtn.innerHTML = expanded
        ? '收起作品 <span aria-hidden="true">↑</span>'
        : '再显示 ' + remain + ' 幅 <span aria-hidden="true">↓</span>';
      if (!expanded) {
        var gallerySec = $('#gallery');
        if (gallerySec) {
          gallerySec.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'start' });
        }
        toggleBtn.focus();
      }
    });
  }

  /* ---------- 灯箱 ---------- */
  var lb = $('#lightbox');
  var lbImg = $('#lbImg');
  var lbCap = $('#lbCap');
  var lbCounter = $('#lbCounter');
  var lbClose = $('#lbClose');
  var lbPrev = $('#lbPrev');
  var lbNext = $('#lbNext');
  var lbError = $('#lbError');
  var lbRetry = $('#lbRetry');
  var lbLive = $('#lbLive');
  var current = 0;
  var lastTrigger = null;
  var loadId = 0;

  function pad(n) { return n < 10 ? '0' + n : String(n); }

  function itemLabel(item) {
    var title = item.title ? item.title + ' · ' : '';
    return title + '作品 ' + item.no + ' · ' + item.credit;
  }

  function setLightboxError(show) {
    if (lbError) lbError.hidden = !show;
    if (lbImg) lbImg.hidden = !!show;
  }

  function renderLightbox() {
    if (!gallery.length || !lbImg) return;
    var item = gallery[current];
    var request = ++loadId;
    setLightboxError(false);
    lbImg.classList.remove('is-ready');
    lbCap.textContent = itemLabel(item);
    lbCounter.textContent = pad(current + 1) + ' / ' + pad(gallery.length);
    announce(lbLive, '第 ' + (current + 1) + ' 幅，共 ' + gallery.length + ' 幅。' + itemLabel(item));

    var probe = new Image();
    probe.onload = function () {
      if (request !== loadId) return;
      lbImg.src = item.src;
      lbImg.alt = item.alt || ('画廊作品 ' + item.no + '，' + item.credit);
      lbImg.hidden = false;
      window.requestAnimationFrame(function () {
        if (request === loadId) lbImg.classList.add('is-ready');
      });
    };
    probe.onerror = function () {
      if (request !== loadId) return;
      lbImg.removeAttribute('src');
      lbImg.alt = '';
      setLightboxError(true);
      announce(lbLive, '图片暂时无法加载');
    };
    probe.src = item.src;

    [current + 1, current - 1].forEach(function (i) {
      var idx = (i + gallery.length) % gallery.length;
      var pre = new Image();
      pre.src = gallery[idx].src;
    });
  }

  function openLightbox(index, trigger) {
    if (!lb || !gallery.length) return;
    current = (index + gallery.length) % gallery.length;
    lastTrigger = trigger || null;
    renderLightbox();
    lb.hidden = false;
    document.body.style.overflow = 'hidden';
    if (lbClose) lbClose.focus();
  }

  function closeLightbox() {
    if (!lb || lb.hidden) return;
    lb.hidden = true;
    document.body.style.overflow = '';
    loadId += 1;
    if (lastTrigger && typeof lastTrigger.focus === 'function') lastTrigger.focus();
  }

  function stepLightbox(dir) {
    if (!lb || lb.hidden) return;
    current = (current + dir + gallery.length) % gallery.length;
    renderLightbox();
  }

  $$('.shot-btn[data-index]').forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button === 1) return;
      e.preventDefault();
      openLightbox(parseInt(btn.getAttribute('data-index'), 10) || 0, btn);
    });
  });

  if (lbClose) lbClose.addEventListener('click', closeLightbox);
  if (lbPrev) lbPrev.addEventListener('click', function () { stepLightbox(-1); });
  if (lbNext) lbNext.addEventListener('click', function () { stepLightbox(1); });
  if (lbRetry) lbRetry.addEventListener('click', function () { renderLightbox(); });
  if (lb) {
    lb.addEventListener('click', function (e) {
      if (e.target === lb || e.target.classList.contains('lb-stage')) closeLightbox();
    });
  }

  document.addEventListener('keydown', function (e) {
    if (!lb || lb.hidden) return;
    if (e.key === 'Escape') { e.preventDefault(); closeLightbox(); }
    else if (e.key === 'ArrowLeft') { e.preventDefault(); stepLightbox(-1); }
    else if (e.key === 'ArrowRight') { e.preventDefault(); stepLightbox(1); }
    else if (e.key === 'Tab') {
      var focusables = [lbClose, lbPrev, lbNext, lbRetry].filter(function (el) {
        return el && !el.hidden && el.offsetParent !== null;
      });
      if (!focusables.length) return;
      var first = focusables[0];
      var last = focusables[focusables.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  });

  var touchStart = null;
  var stage = lb ? $('.lb-stage', lb) : null;
  if (stage) {
    stage.addEventListener('touchstart', function (e) {
      if (e.touches.length !== 1) {
        touchStart = null;
        return;
      }
      touchStart = { x: e.changedTouches[0].clientX, y: e.changedTouches[0].clientY };
    }, { passive: true });
    stage.addEventListener('touchend', function (e) {
      if (!touchStart || e.changedTouches.length !== 1) {
        touchStart = null;
        return;
      }
      var dx = e.changedTouches[0].clientX - touchStart.x;
      var dy = e.changedTouches[0].clientY - touchStart.y;
      touchStart = null;
      if (Math.abs(dx) > 44 && Math.abs(dx) > Math.abs(dy) * 1.2) {
        stepLightbox(dx < 0 ? 1 : -1);
      }
    }, { passive: true });
  }

  /* ---------- 复制 ---------- */
  var copyStatus = $('#copyStatus');
  $$('.copy-btn[data-copy]').forEach(function (copyBtn) {
    var label = copyBtn.getAttribute('data-label') || copyBtn.textContent;
    copyBtn.setAttribute('data-label', label);
    var timer = null;
    var busy = false;

    function restore() {
      copyBtn.textContent = label;
      copyBtn.classList.remove('is-done', 'is-fail');
      copyBtn.disabled = false;
      busy = false;
    }

    function succeed() {
      copyBtn.textContent = '已复制 ✓';
      copyBtn.classList.add('is-done');
      copyBtn.classList.remove('is-fail');
      announce(copyStatus, '已复制 ' + (copyBtn.getAttribute('data-copy') || ''));
      if (timer) window.clearTimeout(timer);
      timer = window.setTimeout(restore, 1800);
    }

    function fail() {
      restore();
      copyBtn.classList.add('is-fail');
      var value = copyBtn.getAttribute('data-copy') || '';
      var target = copyBtn.getAttribute('data-copy-target');
      var node = target ? $(target) : null;
      if (node) {
        var range = document.createRange();
        range.selectNodeContents(node);
        var sel = window.getSelection();
        if (sel) {
          sel.removeAllRanges();
          sel.addRange(range);
        }
      }
      announce(copyStatus, '未能自动复制，请长按或选中号码复制' + (value ? '：' + value : ''));
      if (timer) window.clearTimeout(timer);
      timer = window.setTimeout(function () { copyBtn.classList.remove('is-fail'); }, 2400);
    }

    function fallbackCopy(text) {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.left = '-9999px';
      document.body.appendChild(ta);
      ta.select();
      var ok = false;
      try { ok = document.execCommand('copy'); } catch (err) { ok = false; }
      document.body.removeChild(ta);
      return ok;
    }

    copyBtn.addEventListener('click', function () {
      if (busy) return;
      busy = true;
      copyBtn.disabled = true;
      if (timer) window.clearTimeout(timer);
      var text = copyBtn.getAttribute('data-copy') || '';
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(succeed).catch(function () {
          if (fallbackCopy(text)) succeed();
          else fail();
        });
      } else if (fallbackCopy(text)) {
        succeed();
      } else {
        fail();
      }
    });
  });

  /* ---------- 标语带暂停 ---------- */
  var tickerPause = $('#tickerPause');
  function setTickerPaused(paused) {
    document.documentElement.classList.toggle('ticker-paused', paused);
    if (!tickerPause) return;
    tickerPause.setAttribute('aria-pressed', paused ? 'true' : 'false');
    tickerPause.textContent = paused ? '继续滚动' : '暂停滚动';
  }
  if (tickerPause) {
    if (reduceMotion) setTickerPaused(true);
    tickerPause.addEventListener('click', function () {
      setTickerPaused(!document.documentElement.classList.contains('ticker-paused'));
    });
  }
})();
