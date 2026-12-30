/* Cookie-free portfolio beacon for iamtamilore.github.io (/, /cv/, /guides/).
 * It never writes a visitor cookie or localStorage identifier. The only
 * first-party preference is the opt-in owner shield (?owner=1) so the
 * operator's own recruiter-surface checks never pollute organic traffic.
 * Dwell/scroll are sent in memory and the edge salts + hashes the visitor
 * (no raw IP is stored).
 */
(function () {
  var SITE = "iamtamilore.github.io";
  var q = new URLSearchParams(window.location.search);
  var OWNER_COOKIE = "zp_owner";
  var OWNER_DAYS = 400;
  function readCookie(name) {
    try {
      var parts = ("; " + document.cookie).split("; " + name + "=");
      if (parts.length === 2) return parts.pop().split(";").shift() || "";
    } catch (e) {}
    return "";
  }
  function setOwner(on) {
    try {
      if (on) {
        localStorage.setItem("zp_owner", "1");
        document.cookie = OWNER_COOKIE + "=1; Max-Age=" + (OWNER_DAYS * 86400) + "; Path=/; SameSite=Lax";
      } else {
        localStorage.removeItem("zp_owner");
        document.cookie = OWNER_COOKIE + "=; Max-Age=0; Path=/; SameSite=Lax";
      }
    } catch (e) {}
  }
  function ownerMode() {
    try {
      if (localStorage.getItem("zp_owner") === "1") return true;
    } catch (e) {}
    return readCookie(OWNER_COOKIE) === "1";
  }
  var ownerParam = q.get("owner");
  if (ownerParam === "1" || ownerParam === "true") setOwner(true);
  else if (ownerParam === "0" || ownerParam === "false") setOwner(false);
  var isOwner = ownerMode();
  function isPipelineBot() {
    try {
      if (navigator.webdriver === true) return true;
      var ua = String(navigator.userAgent || "");
      if (/HeadlessChrome|Playwright|Puppeteer|PhantomJS|bot|crawler|spider/i.test(ua)) return true;
    } catch (e) {}
    return q.get("probe") === "1" || q.get("probe") === "true";
  }
  var pipelineBot = isPipelineBot();
  function trafficClass() {
    if (pipelineBot) return "pipeline_bot";
    if (isOwner) return "owner_qa";
    return "organic_human";
  }
  function showOwnerBadge() {
    try {
      var old = document.getElementById("zp-owner-qa-badge");
      if (!isOwner) {
        if (old) old.remove();
        return;
      }
      if (old) return;
      var badge = document.createElement("div");
      badge.id = "zp-owner-qa-badge";
      badge.setAttribute("aria-live", "polite");
      badge.textContent = "[QA MODE \u2014 self-clicks shielded]";
      badge.style.cssText = "position:fixed;right:10px;bottom:10px;z-index:2147483647;padding:4px 8px;border-radius:4px;background:#111;color:#fff;font:600 10px/1.25 system-ui,sans-serif;opacity:.82;pointer-events:none;";
      (document.body || document.documentElement).appendChild(badge);
    } catch (e) {}
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", showOwnerBadge);
  } else {
    showOwnerBadge();
  }
  function pageGroup() {
    var p = String(window.location.pathname || "/");
    if (/^\/cv(?:\/|$)/.test(p)) return "cv";
    if (/^\/linkedin|\/guides?(?:\/|$)/.test(p)) return "guides";
    if (p === "/" || p === "") return "home";
    return "other";
  }
  function inferEndpoint() {
    if (window.ZP_PORTFOLIO_ENDPOINT) return String(window.ZP_PORTFOLIO_ENDPOINT);
    var meta = document.querySelector('meta[name="zp-portfolio-endpoint"]');
    if (meta && meta.content) return meta.content;
    var script = document.currentScript;
    if (script && script.dataset && script.dataset.endpoint) return script.dataset.endpoint;
    return "https://prooftested.pages.dev/api/portfolio-event";
  }
  var ENDPOINT = inferEndpoint();
  var sid = "p-" + Date.now().toString(36) + "-" + Math.random().toString(36).slice(2, 10);
  var t0 = performance.now();
  var maxScrollPct = 0;
  function scrollPctNow() {
    try {
      var el = document.body || document.documentElement;
      var denom = Math.max(1, (el.scrollHeight || 0) - window.innerHeight);
      return Math.max(0, Math.min(100, Math.round((window.scrollY / denom) * 100)));
    } catch (e) {}
    return 0;
  }
  function refreshMaxScroll() {
    var pct = scrollPctNow();
    if (pct > maxScrollPct) maxScrollPct = pct;
    return maxScrollPct;
  }
  window.addEventListener("scroll", refreshMaxScroll, { passive: true });
  function refererHost() {
    try {
      if (!document.referrer) return "direct";
      return new URL(document.referrer).hostname.toLowerCase().replace(/^www\./, "").slice(0, 120) || "direct";
    } catch (e) {}
    return "direct";
  }
  function deviceOsClient() {
    try {
      var ua = String(navigator.userAgent || "");
      if (/iPhone|iPad|iPod/i.test(ua)) return "iOS";
      if (/Android/i.test(ua)) return "Android";
    } catch (e) {}
    return "Desktop";
  }
  function eid() {
    return "pev-" + Date.now().toString(36) + "-" + Math.random().toString(36).slice(2, 10);
  }
  function send(eventType, extra) {
    var scrollPct = refreshMaxScroll();
    var dwellS = Math.round((performance.now() - t0) / 100) / 10;
    var payload = Object.assign({
      event_id: eid(),
      event_type: eventType,
      site: SITE,
      session_id: sid,
      page_path: String(window.location.pathname || "/").slice(0, 200),
      page_group: pageGroup(),
      timestamp: new Date().toISOString(),
      dwell_s: dwellS,
      max_scroll_pct: scrollPct,
      referer_host: refererHost(),
      device_os: deviceOsClient(),
      traffic_class: trafficClass(),
      probe: pipelineBot,
      utm_source: q.get("utm_source") || "direct",
      utm_medium: q.get("utm_medium") || "web",
      utm_campaign: q.get("utm_campaign") || ""
    }, extra || {});
    var raw = JSON.stringify(payload);
    try {
      if (navigator.sendBeacon) {
        if (navigator.sendBeacon(ENDPOINT, new Blob([raw], { type: "application/json" }))) return;
      }
    } catch (e) {}
    try {
      fetch(ENDPOINT, {
        method: "POST",
        mode: "cors",
        headers: { "Content-Type": "application/json" },
        body: raw,
        keepalive: true
      }).catch(function () {});
    } catch (e) {}
  }
  send("portfolio_pageview");
  var lastSent = performance.now();
  setInterval(function () {
    if (document.visibilityState === "visible" && performance.now() - lastSent > 8000) {
      lastSent = performance.now();
      send("portfolio_dwell");
    }
  }, 10000);
  document.addEventListener("visibilitychange", function () {
    if (document.visibilityState === "hidden") send("portfolio_exit");
  });
})();
