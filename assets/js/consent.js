/* ==========================================================================
   Smart Tool Hub — cookie consent + Google Consent Mode v2
   Loaded (defer) by every page. Responsibilities:
     1. set Consent Mode defaults to "denied" BEFORE gtag.js is fetched
     2. show an accessible, bilingual consent bar when no choice is stored
     3. apply the stored choice, and let the visitor change it later
        (footer link with [data-cookie-prefs] re-opens the bar)
   Analytics runs in cookieless mode until consent is granted.
   ========================================================================== */
(function () {
  "use strict";

  var KEY = "sth_consent_v1";
  var MEASURE = "G-DV8VL1EZGJ";

  // base path of the site, derived from this script's own URL
  var self = document.currentScript && document.currentScript.src || "";
  var base = self.replace(/assets\/js\/consent\.js.*$/, "");
  if (!base && document.baseURI) { base = document.baseURI; }

  var T = {
    en: {
      msg: "We use cookies to keep this site working and to understand how it is used. You can accept all cookies, or keep only the essential ones.",
      all: "Accept all",
      ess: "Essential only",
      more: "Cookie Policy",
      label: "Cookie consent"
    },
    zh: {
      msg: "我们使用 Cookie 来保证网站正常运行，并了解网站的使用情况。你可以接受全部 Cookie，或只保留必要 Cookie。",
      all: "全部接受",
      ess: "仅必要",
      more: "Cookie 政策",
      label: "Cookie 同意"
    }
  };

  function lang() {
    return (document.documentElement.lang || "en").toLowerCase().indexOf("zh") === 0 ? "zh" : "en";
  }
  function read() {
    try { return JSON.parse(localStorage.getItem(KEY) || "null"); } catch (e) { return null; }
  }
  function save(v) {
    try { localStorage.setItem(KEY, JSON.stringify(v)); } catch (e) {}
  }

  // ---- 1. Consent Mode v2 defaults (must run before gtag.js loads) ----
  window.dataLayer = window.dataLayer || [];
  function gtag() { dataLayer.push(arguments); }
  window.gtag = gtag;
  gtag("consent", "default", {
    ad_storage: "denied",
    ad_user_data: "denied",
    ad_personalization: "denied",
    analytics_storage: "denied",
    wait_for_update: 500
  });
  gtag("js", new Date());
  gtag("config", MEASURE, { anonymize_ip: true });

  function applyConsent(granted) {
    var s = granted ? "granted" : "denied";
    gtag("consent", "update", {
      ad_storage: s,
      ad_user_data: s,
      ad_personalization: s,
      analytics_storage: s
    });
  }

  // ---- 2. load gtag.js (cookieless until consent) ----
  (function () {
    var s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + MEASURE;
    document.head.appendChild(s);
  })();

  // ---- 3. consent bar ----
  var bar = null, lastLang = null;

  function build() {
    bar = document.createElement("div");
    bar.className = "sth-consent";
    bar.setAttribute("role", "dialog");
    bar.setAttribute("aria-live", "polite");
    bar.innerHTML =
      '<div class="sth-consent__box">' +
        '<p class="sth-consent__txt"></p>' +
        '<div class="sth-consent__btns">' +
          '<a class="sth-consent__link" href="' + base + 'cookie-policy/"></a>' +
          '<button type="button" class="sth-btn" data-act="essential"></button>' +
          '<button type="button" class="sth-btn sth-btn--primary" data-act="all"></button>' +
        '</div>' +
      '</div>';
    document.body.appendChild(bar);

    bar.addEventListener("click", function (e) {
      var b = e.target.closest ? e.target.closest("[data-act]") : null;
      if (!b) { return; }
      var granted = b.getAttribute("data-act") === "all";
      save({ v: 1, analytics: granted, ads: granted, ts: Date.now() });
      applyConsent(granted);
      hide();
    });
    paint();
  }

  function paint() {
    if (!bar) { return; }
    var t = T[lang()];
    lastLang = lang();
    bar.setAttribute("aria-label", t.label);
    bar.querySelector(".sth-consent__txt").textContent = t.msg;
    bar.querySelector(".sth-consent__link").textContent = t.more;
    bar.querySelector('[data-act="essential"]').textContent = t.ess;
    bar.querySelector('[data-act="all"]').textContent = t.all;
  }

  function show() { if (!bar) { build(); } bar.hidden = false; }
  function hide() { if (bar) { bar.hidden = true; } }

  // ---- 4. wiring ----
  function boot() {
    var stored = read();
    if (stored && typeof stored.analytics === "boolean") {
      applyConsent(!!stored.analytics);
    } else {
      show();
    }
    document.addEventListener("click", function (e) {
      var t = e.target.closest ? e.target.closest("[data-cookie-prefs]") : null;
      if (t) { e.preventDefault(); show(); }
    });
    new MutationObserver(function () {
      if (lang() !== lastLang && bar) { paint(); }
    }).observe(document.documentElement, { attributes: true, attributeFilter: ["lang"] });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
