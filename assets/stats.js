/* Built Differently: Besucherstatistik mit PostHog (EU), ohne Cookies und ohne Speicher im Browser.
   Misst: Seitenaufrufe, Klicks, wie weit jemand scrollt, welche Abschnitte er sieht, Klicks auf «Buch holen». */
(function () {
  "use strict";
  if (/bot|crawl|spider|slurp|lighthouse|headless/i.test(navigator.userAgent)) {
    return;
  }

  // Offizieller PostHog-Ladecode (lädt array.js von eu-assets.i.posthog.com).
  !function(t,e){var o,n,p,r;e.__SV||(window.posthog=e,e._i=[],e.init=function(i,s,a){function g(t,e){var o=e.split(".");2==o.length&&(t=t[o[0]],e=o[1]),t[e]=function(){t.push([e].concat(Array.prototype.slice.call(arguments,0)))}}(p=t.createElement("script")).type="text/javascript",p.crossOrigin="anonymous",p.async=!0,p.src=s.api_host.replace(".i.posthog.com","-assets.i.posthog.com")+"/static/array.js",(r=t.getElementsByTagName("script")[0]).parentNode.insertBefore(p,r);var u=e;for(void 0!==a?u=e[a]=[]:a="posthog",u.people=u.people||[],u.toString=function(t){var e="posthog";return"posthog"!==a&&(e+="."+a),t||(e+=" (stub)"),e},u.people.toString=function(){return u.toString(1)+".people (stub)"},o="capture identify alias people.set people.set_once set_config register register_once unregister opt_out_capturing has_opted_out_capturing opt_in_capturing reset isFeatureEnabled onFeatureFlags getFeatureFlag getFeatureFlagPayload reloadFeatureFlags group updateEarlyAccessFeatureEnrollment getEarlyAccessFeatures getActiveMatchingSurveys getSurveys onSessionId".split(" "),n=0;n<o.length;n++)g(u,o[n]);e._i.push([i,s,a])},e.__SV=1)}(document,window.posthog||[]);

  var lang = (document.documentElement.getAttribute("lang") || "de").slice(0, 2);

  window.posthog.init("phc_rqftkKiN2uqvXvrfz8ji5oK7o3ECdM66gpZpexE5Yoer", {
    api_host: "https://eu.i.posthog.com",
    cookieless_mode: "always",
    person_profiles: "identified_only",
    capture_pageview: true,
    capture_pageleave: true,
    autocapture: true,
    disable_session_recording: true,
    disable_surveys: true
  });
  window.posthog.register({ sprache: lang });

  function stelle(el) {
    var box = el.closest ? el.closest("[data-stelle], article[id], section[id], header, footer") : null;
    if (!box) {
      return "unbekannt";
    }
    if (box.getAttribute("data-stelle")) {
      return box.getAttribute("data-stelle");
    }
    return box.id ? box.id.replace(/-d$/, "") : box.tagName.toLowerCase();
  }

  // Klick auf «Buch holen»: das ist der Schritt in den Checkout bei Digistore24.
  document.addEventListener("click", function (event) {
    var link = event.target && event.target.closest ? event.target.closest("[data-kauf]") : null;
    if (!link) {
      return;
    }
    window.posthog.capture("kauf_klick", {
      stelle: stelle(link),
      knopf: (link.textContent || "").replace(/\s+/g, " ").trim().slice(0, 60)
    });
  }, true);

  // Welche Abschnitte jemand wirklich gesehen hat: einmal pro Abschnitt und Besuch.
  if ("IntersectionObserver" in window) {
    var gesehen = {};
    var reihenfolge = 0;
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) {
          return;
        }
        var name = entry.target.id.replace(/-d$/, "");
        if (gesehen[name]) {
          return;
        }
        gesehen[name] = true;
        reihenfolge += 1;
        window.posthog.capture("abschnitt_gesehen", { abschnitt: name, nummer: reihenfolge });
        observer.unobserve(entry.target);
      });
    }, { rootMargin: "-45% 0px -45% 0px", threshold: 0 });
    var start = function () {
      Array.prototype.forEach.call(document.querySelectorAll("main article[id], main section[id], article.chapter[id], section[id]"), function (el) {
        observer.observe(el);
      });
    };
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", start);
    } else {
      start();
    }
  }
})();
