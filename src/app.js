/* 共产合作社区官网交互 */
(function () {
  'use strict';

  var gallery = Array.isArray(window.GALLERY) ? window.GALLERY : [];
  var $ = function (sel, ctx) { return (ctx || document).querySelector(sel); };
  var $$ = function (sel, ctx) { return Array.prototype.slice.call((ctx || document).querySelectorAll(sel)); };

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
  var setMenu = function (open) {
    if (!header || !menuBtn) return;
    header.classList.toggle('nav-open', open);
    menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    menuBtn.textContent = open ? '关闭' : '菜单';
  };
  if (menuBtn) {
    menuBtn.addEventListener('click', function () {
      setMenu(!header.classList.contains('nav-open'));
    });
  }
  if (nav) {
    $$('a', nav).forEach(function (a) {
      a.addEventListener('click', function () { setMenu(false); });
    });
  }
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') setMenu(false);
  });
  window.addEventListener('resize', function () {
    if (window.innerWidth > 900) setMenu(false);
  });
  document.addEventListener('click', function (e) {
    if (!header || !header.classList.contains('nav-open')) return;
    if (!header.contains(e.target)) setMenu(false);
  });

  /* ---------- 滚动显隐 ---------- */
  var reveals = $$('.reveal');
  document.documentElement.classList.add('reveal-ready');
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if ('IntersectionObserver' in window && !reduceMotion) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) {
          en.target.classList.add('in');
          io.unobserve(en.target);
        }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    var revealInView = function () {
      reveals.forEach(function (el) {
        if (el.classList.contains('in')) return;
        var r = el.getBoundingClientRect();
        if (r.top < window.innerHeight * 0.96 && r.bottom > 0) {
          el.classList.add('in');
          io.unobserve(el);
        } else {
          io.observe(el);
        }
      });
    };
    revealInView();
    window.addEventListener('load', revealInView);
    // 兜底：后台标签页 / 嵌入预览等环境下观察器不回调时，2.5 秒后全部显示
    window.setTimeout(function () {
      reveals.forEach(function (el) { el.classList.add('in'); });
    }, 2500);
  } else {
    reveals.forEach(function (el) { el.classList.add('in'); });
  }

  /* ---------- 画廊折叠 ---------- */
  var figures = $$('#galleryGrid .shot');
  var toggleBtn = $('#toggleGallery');
  var VISIBLE_COUNT = 9;
  var expanded = false;
  function applyGalleryState() {
    figures.forEach(function (fig, i) {
      fig.hidden = !expanded && i >= VISIBLE_COUNT;
    });
  }
  if (figures.length > VISIBLE_COUNT && toggleBtn) {
    toggleBtn.hidden = false;
    toggleBtn.addEventListener('click', function () {
      expanded = !expanded;
      applyGalleryState();
      toggleBtn.innerHTML = expanded
        ? '收起作品 <span aria-hidden="true">↑</span>'
        : '查看全部 ' + figures.length + ' 幅作品 <span aria-hidden="true">↓</span>';
      if (!expanded) {
        var gallerySec = $('#gallery');
        if (gallerySec) gallerySec.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    });
    applyGalleryState();
  }

  /* ---------- 灯箱 ---------- */
  var lb = $('#lightbox');
  var lbImg = $('#lbImg');
  var lbCap = $('#lbCap');
  var lbCounter = $('#lbCounter');
  var lbClose = $('#lbClose');
  var lbPrev = $('#lbPrev');
  var lbNext = $('#lbNext');
  var current = 0;
  var lastTrigger = null;

  function pad(n) { return n < 10 ? '0' + n : String(n); }

  function renderLightbox() {
    if (!gallery.length) return;
    var item = gallery[current];
    lbImg.src = item.src;
    lbImg.alt = '画廊作品 ' + item.no + '，' + item.credit;
    lbCap.textContent = item.caption || ('作品 ' + item.no + ' · ' + item.credit);
    lbCounter.textContent = pad(current + 1) + ' / ' + pad(gallery.length);
    // 预加载相邻图片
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
    if (lastTrigger && typeof lastTrigger.focus === 'function') lastTrigger.focus();
  }

  function stepLightbox(dir) {
    if (!lb || lb.hidden) return;
    current = (current + dir + gallery.length) % gallery.length;
    renderLightbox();
  }

  $$('.shot-btn[data-index]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      openLightbox(parseInt(btn.getAttribute('data-index'), 10) || 0, btn);
    });
  });

  if (lbClose) lbClose.addEventListener('click', closeLightbox);
  if (lbPrev) lbPrev.addEventListener('click', function () { stepLightbox(-1); });
  if (lbNext) lbNext.addEventListener('click', function () { stepLightbox(1); });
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
      // 简单焦点循环
      var focusables = [lbClose, lbPrev, lbNext].filter(Boolean);
      var first = focusables[0];
      var last = focusables[focusables.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  });

  // 触屏左右滑动
  var touchX = null;
  var stage = lb ? $('.lb-stage', lb) : null;
  if (stage) {
    stage.addEventListener('touchstart', function (e) {
      touchX = e.changedTouches[0].clientX;
    }, { passive: true });
    stage.addEventListener('touchend', function (e) {
      if (touchX === null) return;
      var dx = e.changedTouches[0].clientX - touchX;
      touchX = null;
      if (Math.abs(dx) > 44) stepLightbox(dx < 0 ? 1 : -1);
    }, { passive: true });
  }

  /* ---------- 复制 QQ ---------- */
  $$('.copy-btn[data-qq]').forEach(function (copyBtn) {
    copyBtn.addEventListener('click', function () {
      var qq = copyBtn.getAttribute('data-qq') || '656669487';
      var orig = copyBtn.textContent;
      var done = function () {
        copyBtn.textContent = '已复制 ✓';
        copyBtn.classList.add('is-done');
        window.setTimeout(function () {
          copyBtn.textContent = orig;
          copyBtn.classList.remove('is-done');
        }, 1800);
      };
      var fallback = function () {
        var ta = document.createElement('textarea');
        ta.value = qq;
        ta.setAttribute('readonly', '');
        ta.style.position = 'fixed';
        ta.style.opacity = '0';
        document.body.appendChild(ta);
        ta.select();
        try { document.execCommand('copy'); done(); } catch (err) { copyBtn.textContent = qq; }
        document.body.removeChild(ta);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(qq).then(done).catch(fallback);
      } else {
        fallback();
      }
    });
  });
})();
