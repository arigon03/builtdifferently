/* Built Differently: scroll plays the film, anchors find the visible layout, buy buttons. */
(function () {
  "use strict";

  // Digistore24-Kauflink. Die deutsche Seite nutzt den Standard, die englische setzt data-buy auf <html>.
  var root = document.documentElement;
  var KAUFLINK = root.hasAttribute("data-buy")
    ? root.getAttribute("data-buy")
    : "https://www.checkout-ds24.com/product/752800";
  var KONTAKT = "builtdifferently.book@gmail.com";
  var EN = (root.getAttribute("lang") || "").indexOf("en") === 0;
  var SQ = (root.getAttribute("lang") || "").indexOf("sq") === 0;

  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var portraitQuery = window.matchMedia("(orientation: portrait) and (max-width: 1024px)");

  /* ---------------- anchors + buy buttons ---------------- */

  function visibleTarget(id) {
    var base = id.replace(/-d$/, "");
    var candidates = [base, base + "-d"];
    for (var i = 0; i < candidates.length; i++) {
      var el = document.getElementById(candidates[i]);
      if (el && el.getClientRects().length > 0) {
        return el;
      }
    }
    return null;
  }

  if (KAUFLINK) {
    Array.prototype.forEach.call(document.querySelectorAll("[data-kauf]"), function (a) {
      a.href = KAUFLINK;
      a.target = "_blank";
      a.rel = "noopener";
    });
  }

  document.addEventListener("click", function (event) {
    var link = event.target && event.target.closest ? event.target.closest("a") : null;
    if (!link) {
      return;
    }
    if (link.hasAttribute("data-kauf") && !KAUFLINK) {
      event.preventDefault();
      if (!link.parentElement.querySelector(".kauf-hinweis")) {
        var note = document.createElement("p");
        note.className = "kauf-hinweis";
        note.setAttribute("role", "status");
        note.appendChild(
          document.createTextNode(EN ? "Sales open very soon. Questions to " : SQ ? "Shitja hapet shumë shpejt. Pyetje te " : "Der Verkauf startet in Kürze. Fragen an ")
        );
        var mail = document.createElement("span");
        mail.textContent = KONTAKT;
        note.appendChild(mail);
        link.insertAdjacentElement("afterend", note);
      }
      return;
    }
    var href = link.getAttribute("href") || "";
    if (href.charAt(0) !== "#" || href.length < 2) {
      return;
    }
    var el = visibleTarget(href.slice(1));
    if (!el) {
      return;
    }
    event.preventDefault();
    el.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "start" });
    try {
      history.replaceState(null, "", "#" + href.slice(1).replace(/-d$/, ""));
    } catch (e) {
      /* ignore */
    }
  });

  if (location.hash.length > 1) {
    var initial = visibleTarget(location.hash.slice(1));
    if (initial) {
      requestAnimationFrame(function () {
        initial.scrollIntoView({ block: "start" });
      });
    }
  }

  /* ---------------- the film ---------------- */

  var journey = document.querySelector(".journey");
  if (!journey) {
    return;
  }
  var video = journey.querySelector("video");
  var stillImg = journey.querySelector(".journey__media img");
  var stillSource = journey.querySelector(".journey__media source");
  var bar = journey.querySelector(".journey__progress");
  var stage = journey.querySelector(".journey__stage");
  var chapters = Array.prototype.slice.call(journey.querySelectorAll(".chapter"));
  var routeButtons = Array.prototype.slice.call(journey.querySelectorAll(".journey__route button"));

  var ready = false;
  var seeking = false;
  var pendingTime = -1;
  var active = -1;
  var ticking = false;
  var blobUrl = null;
  var clipKind = null;

  function clipFor() {
    return portraitQuery.matches ? "mobil" : "desktop";
  }

  function scrollState() {
    var rect = journey.getBoundingClientRect();
    // Höhe der Bühne statt window.innerHeight: bleibt gleich, wenn die Browserleiste beim Scrollen ein- und ausfährt
    var fixedVh = parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--bd-vh")) * 100;
    var total = Math.max(1, journey.offsetHeight - (fixedVh || (stage ? stage.offsetHeight : window.innerHeight)));
    var scrolled = Math.min(Math.max(-rect.top, 0), total);
    var n = chapters.length;
    var index = n - 1;
    for (var i = 0; i < n; i++) {
      var end = i < n - 1 ? chapters[i + 1].offsetTop : total;
      if (scrolled < end) {
        index = i;
        break;
      }
    }
    var start = chapters[index].offsetTop;
    var stop = index < n - 1 ? chapters[index + 1].offsetTop : total;
    var local = stop > start ? Math.min(Math.max((scrolled - start) / (stop - start), 0), 1) : 1;
    return { index: index, film: (index + local) / n, progress: scrolled / total };
  }

  function setActive(index) {
    if (index === active) {
      return;
    }
    active = index;
    routeButtons.forEach(function (b, i) {
      if (i === index) {
        b.setAttribute("aria-current", "step");
      } else {
        b.removeAttribute("aria-current");
      }
    });
    if (reduceMotion) {
      var ch = chapters[index];
      var kind = clipFor();
      var still = ch.getAttribute("data-still-" + kind);
      if (still) {
        if (stillSource) {
          stillSource.srcset = ch.getAttribute("data-still-mobil");
        }
        stillImg.src = ch.getAttribute("data-still-desktop");
      }
    }
  }

  function seekTo(t) {
    if (!ready) {
      return;
    }
    if (seeking) {
      pendingTime = t;
      return;
    }
    if (Math.abs(video.currentTime - t) < 0.015) {
      return;
    }
    seeking = true;
    try {
      video.currentTime = t;
    } catch (e) {
      seeking = false;
    }
  }

  function update() {
    ticking = false;
    var s = scrollState();
    if (bar) {
      bar.style.setProperty("--p", s.progress.toFixed(4));
    }
    setActive(s.index);
    if (ready && video.duration) {
      seekTo(s.film * Math.max(0, video.duration - 0.05));
    }
  }

  function requestUpdate() {
    if (!ticking) {
      ticking = true;
      requestAnimationFrame(update);
    }
  }

  routeButtons.forEach(function (b, i) {
    b.addEventListener("click", function () {
      var top = journey.getBoundingClientRect().top + window.scrollY + chapters[i].offsetTop + 2;
      window.scrollTo({ top: top, behavior: reduceMotion ? "auto" : "smooth" });
    });
  });

  window.addEventListener("scroll", requestUpdate, { passive: true });
  window.addEventListener("resize", requestUpdate);
  update();

  if (reduceMotion || !video) {
    return;
  }

  video.muted = true;
  video.addEventListener("seeked", function () {
    seeking = false;
    if (!journey.classList.contains("is-live")) {
      journey.classList.add("is-live");
    }
    if (pendingTime >= 0) {
      var t = pendingTime;
      pendingTime = -1;
      seekTo(t);
    }
  });
  video.addEventListener("loadeddata", function () {
    ready = true;
    video.pause();
    var s = scrollState();
    var t = s.film * Math.max(0, video.duration - 0.05);
    seeking = true;
    video.currentTime = t > 0.01 ? t : 0.01;
  });

  function load() {
    var kind = clipFor();
    if (kind === clipKind) {
      return;
    }
    clipKind = kind;
    ready = false;
    seeking = false;
    journey.classList.remove("is-live");
    var src = video.getAttribute("data-src-" + kind);
    var setSrc = function (url) {
      video.src = url;
      video.load();
    };
    if (window.fetch && window.URL && URL.createObjectURL) {
      fetch(src)
        .then(function (r) {
          if (!r.ok) {
            throw new Error("HTTP " + r.status);
          }
          return r.blob();
        })
        .then(function (blob) {
          if (clipKind !== kind) {
            return;
          }
          if (blobUrl) {
            URL.revokeObjectURL(blobUrl);
          }
          blobUrl = URL.createObjectURL(blob);
          setSrc(blobUrl);
        })
        .catch(function () {
          setSrc(src);
        });
    } else {
      setSrc(src);
    }
  }

  // iOS only paints a muted inline video after it has played once.
  document.addEventListener(
    "touchstart",
    function () {
      var p = video.play();
      if (p && p.then) {
        p.then(function () {
          video.pause();
          requestUpdate();
        }).catch(function () {});
      }
    },
    { once: true, passive: true }
  );

  if (portraitQuery.addEventListener) {
    portraitQuery.addEventListener("change", load);
  }

  if (document.readyState === "complete") {
    load();
  } else {
    window.addEventListener("load", load);
  }
})();

/* ---------- Reichweite: Pfeile für das Reel-Karussell (Desktop) ---------- */
(function () {
  function init() {
    document.querySelectorAll("#reichweite-d, [data-karussell]").forEach(function (sec) {
      var track = sec.querySelector(".bd-reels");
      var btns = sec.querySelectorAll(".bd-reels-btn");
      if (!track || !btns.length) return;
      var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      function update() {
        var max = track.scrollWidth - track.clientWidth - 2;
        btns[0].disabled = track.scrollLeft <= 2;
        btns[1].disabled = track.scrollLeft >= max;
      }
      btns.forEach(function (b) {
        b.addEventListener("click", function () {
          var card = track.querySelector(".bd-reel");
          var step = card ? card.getBoundingClientRect().width + 28 : track.clientWidth * 0.8;
          track.scrollBy({ left: step * Number(b.getAttribute("data-dir")), behavior: reduce ? "auto" : "smooth" });
        });
      });
      track.addEventListener("scroll", update, { passive: true });
      window.addEventListener("resize", update);
      update();
    });
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();

/* Durchblätter-Video auf dem Handy-Bild: lädt erst kurz vor dem Sichtbereich und läuft nur, solange es zu sehen ist. */
(function () {
  "use strict";
  var vids = Array.prototype.slice.call(document.querySelectorAll("video.bd-handy"));
  if (!vids.length || !("IntersectionObserver" in window)) {
    return;
  }
  if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    return;
  }
  function play(v) {
    var p = v.play();
    if (p && p.catch) {
      p.catch(function () {});
    }
  }
  function load(v) {
    var src = v.getAttribute("data-src");
    var set = function (url) {
      v.src = url;
      v.load();
      play(v);
    };
    v.muted = true;
    if (window.fetch && window.URL && URL.createObjectURL) {
      fetch(src)
        .then(function (r) {
          if (!r.ok) {
            throw new Error("HTTP " + r.status);
          }
          return r.blob();
        })
        .then(function (blob) {
          set(URL.createObjectURL(blob));
        })
        .catch(function () {
          set(src);
        });
    } else {
      set(src);
    }
  }
  var io = new IntersectionObserver(
    function (entries) {
      entries.forEach(function (e) {
        var v = e.target;
        if (e.isIntersecting) {
          if (!v.getAttribute("data-geladen")) {
            v.setAttribute("data-geladen", "1");
            load(v);
          } else {
            play(v);
          }
        } else if (!v.paused) {
          v.pause();
        }
      });
    },
    { rootMargin: "200px 0px" }
  );
  vids.forEach(function (v) {
    io.observe(v);
  });
})();

/* Sprachwahl merken: wer selbst DE, EN oder SQ antippt, wird auf der Startseite nicht mehr automatisch umgeleitet. */
(function () {
  "use strict";
  document.addEventListener("click", function (e) {
    var a = e.target && e.target.closest ? e.target.closest("a[hreflang]") : null;
    if (!a) {
      return;
    }
    var l = a.getAttribute("hreflang");
    if (l === "de" || l === "en" || l === "sq") {
      try {
        localStorage.setItem("bd-lang", l);
      } catch (err) {}
    }
  });
})();
