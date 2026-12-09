(function () {
  "use strict";

  // мобільне меню
  var burger = document.querySelector(".burger");
  var nav = document.getElementById("nav");
  var header = document.querySelector(".site-header");
  function setHeaderH() { if (header) document.documentElement.style.setProperty("--header-h", header.offsetHeight + "px"); }
  setHeaderH();
  window.addEventListener("resize", setHeaderH);
  if (burger && nav) {
    burger.addEventListener("click", function () {
      setHeaderH();
      var open = nav.classList.toggle("is-open");
      burger.setAttribute("aria-expanded", String(open));
      document.body.classList.toggle("nav-open", open);
    });
    nav.addEventListener("click", function (e) {
      if (e.target.closest("a")) { nav.classList.remove("is-open"); burger.setAttribute("aria-expanded", "false"); document.body.classList.remove("nav-open"); }
    });
    document.addEventListener("click", function (e) {
      if (!nav.classList.contains("is-open")) return;
      if (e.target.closest("#nav") || e.target.closest(".burger")) return;
      nav.classList.remove("is-open"); burger.setAttribute("aria-expanded", "false"); document.body.classList.remove("nav-open");
    });
  }

  // копіювання реквізитів в 1 клік
  document.addEventListener("click", function (e) {
    var btn = e.target.closest("[data-copy]");
    if (!btn) return;
    var text = btn.getAttribute("data-copy");
    var box = btn.parentElement.querySelector(".copy-status") || btn.closest("div").querySelector(".copy-status");
    function done(ok) { if (box) { box.textContent = ok ? "Реквізити скопійовано." : "Не вдалося скопіювати. Виділіть текст вручну."; setTimeout(function () { box.textContent = ""; }, 3000); } }
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(function () { done(true); }, function () { done(false); });
    } else {
      var ta = document.createElement("textarea");
      ta.value = text; ta.style.position = "fixed"; ta.style.opacity = "0";
      document.body.appendChild(ta); ta.select();
      var ok = false; try { ok = document.execCommand("copy"); } catch (err) {}
      document.body.removeChild(ta); done(ok);
    }
  });

  // фільтр об'єктів за замовником
  var grid = document.getElementById("project-grid");
  if (grid) {
    var cards = grid.querySelectorAll(".pcard");
    var status = document.getElementById("project-filter-status");
    var nameEl = document.getElementById("project-filter-name");
    var emptyEl = document.getElementById("project-empty");
    var partnerBtns = document.querySelectorAll(".partner");

    function applyFilter(slug, name) {
      var shown = 0;
      cards.forEach(function (c) {
        var ok = !slug || c.dataset.developer === slug;
        c.hidden = !ok;
        if (ok) shown++;
      });
      partnerBtns.forEach(function (b) { b.setAttribute("aria-pressed", String(!!slug && b.dataset.partner === slug)); });
      status.hidden = !slug;
      if (slug) nameEl.textContent = name;
      emptyEl.hidden = shown !== 0 || !slug;
    }
    partnerBtns.forEach(function (b) {
      b.addEventListener("click", function () {
        var same = b.getAttribute("aria-pressed") === "true";
        applyFilter(same ? "" : b.dataset.partner, b.dataset.name);
        if (!same) document.getElementById("projects").scrollIntoView({ behavior: "smooth" });
      });
    });
    var reset = document.getElementById("project-filter-reset");
    if (reset) reset.addEventListener("click", function () { applyFilter("", ""); });
  }

  // фільтр каталогу без перезавантаження
  var cgrid = document.getElementById("catalog-grid");
  if (cgrid) {
    var items = cgrid.querySelectorAll(".pcard");
    var chips = document.querySelectorAll(".chip");
    var cempty = document.getElementById("catalog-empty");
    chips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        var cat = chip.dataset.cat, n = 0;
        chips.forEach(function (c) {
          var on = c === chip;
          c.classList.toggle("is-active", on);
          c.setAttribute("aria-pressed", String(on));
        });
        items.forEach(function (it) {
          var ok = cat === "all" || it.dataset.category === cat;
          it.hidden = !ok;
          if (ok) n++;
        });
        cempty.hidden = n !== 0;
      });
    });
  }

  // модальна заявка
  var modal = document.getElementById("lead-modal");
  var form = document.getElementById("lead-form");
  if (modal && form) {
    var subjectInput = document.getElementById("lead-subject");
    var subjectLabel = document.getElementById("lead-subject-label");
    var statusEl = form.querySelector(".form-status");
    var submitBtn = form.querySelector("button[type=submit]");

    function clearErrors() {
      form.querySelectorAll("[data-err]").forEach(function (e) { e.textContent = ""; });
      statusEl.textContent = ""; statusEl.className = "form-status";
    }
    function openModal(subject) {
      subjectInput.value = subject; subjectLabel.textContent = subject;
      document.getElementById("lead-source").value = location.pathname;
      clearErrors();
      if (typeof modal.showModal === "function") modal.showModal(); else modal.setAttribute("open", "");
      form.elements.name.focus();
    }
    function closeModal() { if (modal.close) modal.close(); else modal.removeAttribute("open"); }

    document.addEventListener("click", function (e) {
      var t = e.target.closest("[data-lead]");
      if (t) { e.preventDefault(); if (nav) nav.classList.remove("is-open"); document.body.classList.remove("nav-open"); openModal(t.dataset.lead); }
    });
    modal.querySelector("[data-close]").addEventListener("click", closeModal);
    modal.addEventListener("click", function (e) { if (e.target === modal) closeModal(); });

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      clearErrors();
      submitBtn.disabled = true;
      fetch(form.action, { method: "POST", body: new FormData(form), headers: { "X-Requested-With": "XMLHttpRequest" } })
        .then(function (r) { return r.json().then(function (d) { return { ok: r.ok, d: d }; }); })
        .then(function (res) {
          if (res.ok && res.d.ok) {
            statusEl.textContent = "Заявку надіслано. Ми зателефонуємо вам найближчим часом.";
            statusEl.className = "form-status ok";
            form.reset();
            subjectInput.value = subjectLabel.textContent;
            setTimeout(closeModal, 2200);
          } else {
            var errs = (res.d && res.d.errors) || {};
            Object.keys(errs).forEach(function (k) {
              var el = form.querySelector('[data-err="' + k + '"]');
              if (el) el.textContent = errs[k];
            });
            statusEl.textContent = "Перевірте поля форми й надішліть ще раз.";
            statusEl.className = "form-status fail";
          }
        })
        .catch(function () {
          statusEl.textContent = "Не вдалося надіслати заявку. Спробуйте ще раз або зателефонуйте нам.";
          statusEl.className = "form-status fail";
        })
        .finally(function () { submitBtn.disabled = false; });
    });
  }

  // вступний екран: логотип з центру «летить» у шапку й залишається там
  var intro = document.getElementById("intro");
  var hbrand = document.querySelector(".site-header .brand");
  if (intro && !document.documentElement.classList.contains("intro-on")) { intro.remove(); intro = null; }
  if (intro) {
    var root = document.documentElement, fly = null, r0 = null, left = false;
    window.scrollTo({ top: 0, left: 0, behavior: "instant" });
    var built = false;
    var build = function () {
      if (built || left) return; built = true;
      if (hbrand) {
        r0 = hbrand.getBoundingClientRect();
        fly = hbrand.cloneNode(true);
        fly.removeAttribute("href"); fly.removeAttribute("aria-label");
        fly.className = "brand intro-fly"; fly.setAttribute("aria-hidden", "true");
        fly.style.left = r0.left + "px"; fly.style.top = r0.top + "px";
        document.body.appendChild(fly);
        fly.style.width = "max-content"; fly.style.maxWidth = "none";
        var fw = fly.offsetWidth || r0.width, fh = fly.offsetHeight || r0.height;
        var S = Math.min((window.innerWidth - 40) * 0.92, 720) / fw;
        var dx = window.innerWidth / 2 - r0.left - fw * S / 2;
        var dy = window.innerHeight / 2 - 24 - r0.top - fh * S / 2;
        fly.style.transform = "translate(" + dx + "px," + dy + "px) scale(" + S + ")";
        requestAnimationFrame(function () { requestAnimationFrame(function () { fly.classList.add("is-in"); }); });
      }
      setTimeout(leave, 2700);
    };
    var leave = function () {
      if (left) return; left = true;
      window.scrollTo({ top: 0, left: 0, behavior: "instant" });
      intro.classList.add("is-leaving");
      if (fly) {
        var r1 = hbrand.getBoundingClientRect();
        fly.classList.add("is-flying");
        fly.style.transform = "translate(" + (r1.left - r0.left) + "px," + (r1.top - r0.top) + "px) scale(1)";
      }
      setTimeout(function () {
        root.classList.remove("intro-on");
        intro.remove();
        if (fly) fly.remove();
        if (location.hash) { var tg = document.getElementById(location.hash.slice(1)); if (tg) tg.scrollIntoView(); }
      }, 1100);
    };
    // чекаємо шрифти, щоб розмір логотипа був точним
    (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(build);
    setTimeout(build, 1500);
    intro.addEventListener("click", leave);
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") leave(); });
  }

  // підсвітка ліній сітки на першому екрані (слід від курсора, гасне ~1,8 с)
  var hero = document.getElementById("hero");
  var glow = hero && hero.querySelector(".hero-glow");
  if (glow && window.matchMedia("(hover: hover) and (prefers-reduced-motion: no-preference)").matches) {
    var CELL = 56, HALF = 260, lastX = -9999, lastY = -9999;
    var mod = function (n, m) { return ((n % m) + m) % m; };
    hero.addEventListener("mousemove", function (e) {
      var r = hero.getBoundingClientRect();
      var x = e.clientX - r.left, y = e.clientY - r.top;
      var dx = x - lastX, dy = y - lastY;
      if (dx * dx + dy * dy < 28 * 28) return;
      lastX = x; lastY = y;
      var left = x - HALF, top = y - HALF;
      var spot = document.createElement("span");
      spot.className = "hero-spot";
      spot.style.left = left + "px";
      spot.style.top = top + "px";
      spot.style.setProperty("--bx", mod(-left, CELL) + "px");
      spot.style.setProperty("--by", mod(-top, CELL) + "px");
      spot.addEventListener("animationend", function () { spot.remove(); });
      glow.appendChild(spot);
      while (glow.children.length > 60) glow.removeChild(glow.firstChild);
    });
    hero.addEventListener("mouseleave", function () { lastX = lastY = -9999; });
  }
})();

// слайдшоу об'єктів у рамці на першому екрані
(function () {
  var box = document.getElementById("hero-slides");
  if (!box) return;
  var slides = box.querySelectorAll(".hero-slide");
  if (slides.length < 2) return;
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  // решту фото підвантажуємо по черзі, а не всі одразу, заздалегідь (щоб на показі не було чорного кадру)
  function load(i) { var el = slides[i % slides.length].querySelector("img"), src = el && el.getAttribute("data-src"); if (src) { el.src = src; el.removeAttribute("data-src"); } }
  load(1);
  (function preloadRest() {
    var i = 2;
    var t = setInterval(function () {
      if (i >= slides.length) { clearInterval(t); return; }
      load(i); i++;
    }, 350);
  })();
  var cap = box.querySelector(".hero-caption"), bar = box.querySelector(".hero-progress i");
  var cur = 0, timer = null, DELAY = 5000;
  function runBar() { bar.classList.remove("run"); void bar.offsetWidth; bar.classList.add("run"); }
  function show(n) {
    slides[cur].classList.remove("is-active");
    cur = n;
    load(cur); load(cur + 1); load(cur + 2);
    slides[cur].classList.add("is-active");
    cap.classList.add("is-out");
    setTimeout(function () { cap.textContent = slides[cur].getAttribute("data-caption"); cap.classList.remove("is-out"); }, 700);
    runBar();
  }
  function next() { show((cur + 1) % slides.length); }
  function start() { runBar(); timer = setInterval(next, DELAY); }
  function stop() { clearInterval(timer); timer = null; bar.classList.remove("run"); }
  // стартуємо після вступної анімації
  var wait = document.documentElement.classList.contains("intro-on") ? 3800 : 800;
  setTimeout(function () { if (!document.hidden) start(); }, wait);
  document.addEventListener("visibilitychange", function () { if (document.hidden) { if (timer) stop(); } else if (!timer) start(); });
})();

