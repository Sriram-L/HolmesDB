(function () {
  "use strict";

  var SVG_NS = "http://www.w3.org/2000/svg";
  var CELL = 36, GAP = 4, PAD = 30, CELL_H = 36;
  var COLORS = { accent: "c-accent", blue: "c-blue", green: "c-green", orange: "c-orange", muted: "c-muted" };
  var cache = new Map();

  function make(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined) node.textContent = String(text);
    return node;
  }

  function svg(tag, attrs, text) {
    var node = document.createElementNS(SVG_NS, tag);
    Object.keys(attrs || {}).forEach(function (k) { node.setAttribute(k, String(attrs[k])); });
    if (text !== undefined) node.textContent = String(text);
    return node;
  }

  function load(url) {
    if (!cache.has(url)) {
      cache.set(url, fetch(url).then(function (res) {
        if (!res.ok) throw new Error("HTTP " + res.status);
        return res.json();
      }).then(function (data) {
        if (!data || data.v !== 1 || !Array.isArray(data.code) ||
            !Array.isArray(data.frames) || !data.frames.length) {
          throw new Error("unsupported trace format");
        }
        return data;
      }));
    }
    return cache.get(url);
  }

  function initAll() {
    Array.prototype.forEach.call(document.querySelectorAll("a.px-viz:not([data-px-ready])"), mount);
  }

  function mount(link) {
    link.setAttribute("data-px-ready", "1");
    load(link.href).then(function (data) {
      if (!link.isConnected) return;
      var root = build(data);
      var state = {
        data: data, root: root, i: 0, active: -1,
        playing: false, timer: null, speed: 1, varEls: {}
      };
      wire(state);
      var target = link;
      var parent = link.parentElement;
      if (parent && parent.tagName === "P" && parent.childNodes.length === 1) target = parent;
      target.parentNode.replaceChild(root, target);
      render(state, 0);
    }).catch(function (err) {
      if (!link.isConnected) return;
      link.appendChild(make("span", "px-viz__error", " (trace unavailable: " + err.message + ")"));
    });
  }

  function build(data) {
    var root = make("div", "px-viz");
    root.setAttribute("role", "group");
    root.setAttribute("aria-label", "Visualizer: " + data.title);
    root.tabIndex = 0;

    var head = make("div", "px-viz__head");
    head.appendChild(make("span", "px-viz__title", data.title));
    head.appendChild(make("span", "px-viz__step"));
    root.appendChild(head);

    var body = make("div", "px-viz__body");
    var code = make("div", "highlight px-viz__code");
    var pre = make("pre");
    var source = make("code");
    data.code.forEach(function (html, idx) {
      var line = make("span", "px-viz__line");
      line.appendChild(make("span", "px-viz__ln", idx + 1));
      var text = make("span", "px-viz__src");
      text.innerHTML = html;
      line.appendChild(text);
      source.appendChild(line);
    });
    pre.appendChild(source);
    code.appendChild(pre);
    body.appendChild(code);

    var side = make("div", "px-viz__side");
    side.appendChild(make("div", "px-viz__view"));
    side.appendChild(make("div", "px-viz__vars"));
    var note = make("p", "px-viz__note");
    note.setAttribute("aria-live", "polite");
    side.appendChild(note);
    body.appendChild(side);
    root.appendChild(body);

    var bar = make("div", "px-viz__bar");
    [["reset", "reset"], ["prev", "prev"], ["next", "next"], ["play", "play"]].forEach(function (pair) {
      var btn = make("button", "px-viz__btn", pair[1]);
      btn.type = "button";
      btn.dataset.act = pair[0];
      btn.setAttribute("aria-label", pair[1] + (pair[0] === "play" ? " or pause" : ""));
      bar.appendChild(btn);
    });
    var range = make("input", "px-viz__range");
    range.type = "range";
    range.min = "0";
    range.max = String(data.frames.length - 1);
    range.setAttribute("aria-label", "Step");
    bar.appendChild(range);
    var speedLabel = make("label", "px-viz__hint", "speed ");
    var speed = make("select", "px-viz__speed");
    ["0.5", "1", "2"].forEach(function (value) {
      var option = make("option", "", value + "x");
      option.value = value;
      speed.appendChild(option);
    });
    speed.value = "1";
    speed.setAttribute("aria-label", "Playback speed");
    speedLabel.appendChild(speed);
    bar.appendChild(speedLabel);
    root.appendChild(bar);

    return root;
  }

  function wire(state) {
    var root = state.root;
    root.querySelector(".px-viz__bar").addEventListener("click", function (e) {
      var btn = e.target.closest("button[data-act]");
      if (!btn) return;
      var act = btn.dataset.act;
      if (act === "play") { togglePlay(state); return; }
      stop(state);
      var last = state.data.frames.length - 1;
      if (act === "reset") render(state, 0);
      else if (act === "prev") render(state, Math.max(0, state.i - 1));
      else if (act === "next") render(state, Math.min(last, state.i + 1));
    });
    var range = root.querySelector(".px-viz__range");
    range.addEventListener("input", function () {
      stop(state);
      render(state, Number(range.value));
    });
    root.querySelector(".px-viz__speed").addEventListener("change", function (e) {
      state.speed = Number(e.target.value);
    });
    root.addEventListener("keydown", function (e) {
      if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
      if (e.target.closest("input, select, button")) return;
      var last = state.data.frames.length - 1;
      var next = null;
      if (e.key === "ArrowLeft") next = Math.max(0, state.i - 1);
      else if (e.key === "ArrowRight") next = Math.min(last, state.i + 1);
      else if (e.key === "Home") next = 0;
      else if (e.key === "End") next = last;
      else if (e.key === " " || e.key === "Spacebar") {
        e.preventDefault();
        togglePlay(state);
        return;
      }
      if (next === null) return;
      e.preventDefault();
      stop(state);
      render(state, next);
    });
  }

  function togglePlay(state) {
    if (state.playing) { stop(state); return; }
    if (state.i >= state.data.frames.length - 1) render(state, 0);
    state.playing = true;
    updatePlay(state);
    state.timer = setTimeout(function () { step(state); }, 900 / state.speed);
  }

  function step(state) {
    state.timer = null;
    if (!state.playing || !state.root.isConnected) return;
    if (state.i >= state.data.frames.length - 1) { stop(state); return; }
    render(state, state.i + 1);
    state.timer = setTimeout(function () { step(state); }, 900 / state.speed);
  }

  function stop(state) {
    if (state.timer !== null) clearTimeout(state.timer);
    state.timer = null;
    if (state.playing) {
      state.playing = false;
      updatePlay(state);
    }
  }

  function updatePlay(state) {
    var btn = state.root.querySelector('[data-act="play"]');
    btn.textContent = state.playing ? "pause" : "play";
    btn.setAttribute("aria-pressed", String(state.playing));
  }

  function valueOf(frame, name) {
    if (!frame || !Object.prototype.hasOwnProperty.call(frame.vars || {}, name)) return null;
    var value = frame.vars[name];
    return value === undefined || value === null ? null : String(value);
  }

  function render(state, i) {
    var data = state.data;
    var frame = data.frames[i];
    var root = state.root;
    var last = data.frames.length - 1;
    state.i = i;

    var lines = root.querySelectorAll(".px-viz__line");
    if (state.active >= 0 && lines[state.active]) lines[state.active].classList.remove("is-active");
    var active = Math.max(0, Math.min(lines.length - 1, Number(frame.line) - 1));
    if (lines[active]) {
      lines[active].classList.add("is-active");
      state.active = active;
      var panel = root.querySelector(".px-viz__code");
      var top = lines[active].offsetTop;
      if (top < panel.scrollTop) panel.scrollTop = top;
      else if (top + lines[active].offsetHeight > panel.scrollTop + panel.clientHeight) {
        panel.scrollTop = top + lines[active].offsetHeight - panel.clientHeight;
      }
    } else {
      state.active = -1;
    }

    var varsBox = root.querySelector(".px-viz__vars");
    if (!Object.keys(state.varEls).length) {
      data.frames.forEach(function (f) {
        Object.keys(f.vars || {}).forEach(function (name) {
          if (state.varEls[name]) return;
          var cell = make("div", "px-viz__var");
          cell.appendChild(make("b", "", name));
          cell.appendChild(make("span", ""));
          varsBox.appendChild(cell);
          state.varEls[name] = cell;
        });
      });
    }
    Object.keys(state.varEls).forEach(function (name) {
      var cell = state.varEls[name];
      var current = valueOf(frame, name);
      cell.querySelector("span").textContent = current === null ? "—" : current;
      var changed = i > 0 && current !== valueOf(data.frames[i - 1], name);
      if (cell._pxTimer) clearTimeout(cell._pxTimer);
      cell.classList.toggle("is-changed", changed);
      if (changed) {
        cell._pxTimer = setTimeout(function () { cell.classList.remove("is-changed"); }, 600);
      }
    });

    renderView(state, frame);

    root.querySelector(".px-viz__step").textContent = "step " + (i + 1) + " / " + data.frames.length;
    root.querySelector(".px-viz__note").textContent = frame.note || "";
    var range = root.querySelector(".px-viz__range");
    range.value = String(i);
    range.setAttribute("aria-valuetext", "step " + (i + 1) + " of " + data.frames.length +
      (frame.note ? ": " + frame.note : ""));
    root.querySelector('[data-act="reset"]').disabled = i === 0;
    root.querySelector('[data-act="prev"]').disabled = i === 0;
    root.querySelector('[data-act="next"]').disabled = i === last;
  }

  function renderView(state, frame) {
    var data = state.data;
    var values = frame.values || (data.view && data.view.values) || [];
    var n = values.length;
    var width = PAD * 2 + n * CELL + Math.max(0, n - 1) * GAP;
    var graphic = svg("svg", {
      width: width, height: 124, viewBox: "0 0 " + width + " 124",
      role: "img", "aria-label": "array view"
    });
    var live = frame.live || [0, n];
    var probes = frame.probe || [];
    var answers = frame.answer || [];

    for (var k = 0; k < n; k++) {
      var x = PAD + k * (CELL + GAP);
      var cls = "cell";
      if (k < live[0] || k >= live[1]) cls += " is-dead";
      if (probes.indexOf(k) >= 0) cls += " is-probe";
      if (answers.indexOf(k) >= 0) cls += " is-answer";
      var cell = svg("g", { "class": cls });
      cell.appendChild(svg("rect", { x: x, y: 24, width: CELL, height: CELL_H, rx: 2 }));
      cell.appendChild(svg("text", { x: x + CELL / 2, y: 24 + CELL_H / 2 }, values[k]));
      graphic.appendChild(cell);
      graphic.appendChild(svg("text", { "class": "idx", x: x + CELL / 2, y: 76 }, k));
    }

    var names = Object.keys(data.pointers || {});
    var boundaries = {}, cells = {};
    names.forEach(function (name) {
      var spec = data.pointers[name];
      var at = frame.ptr && frame.ptr[name];
      if (!spec || at === undefined || at === null) return;
      if (spec.at === "boundary") (boundaries[at] || (boundaries[at] = [])).push(name);
      else if (spec.at === "cell") (cells[at] || (cells[at] = [])).push(name);
    });

    Object.keys(boundaries).forEach(function (key) {
      var idx = Number(key);
      var x = idx >= n ? PAD + n * (CELL + GAP) - GAP : PAD + idx * (CELL + GAP);
      var namesHere = boundaries[key];
      var color = COLORS[data.pointers[namesHere[0]].color] || "c-accent";
      var ptr = svg("g", { "class": "ptr " + color });
      ptr.appendChild(svg("line", { x1: x, y1: 4, x2: x, y2: 66 }));
      ptr.appendChild(svg("text", { x: x, y: 16, "text-anchor": "middle" }, namesHere.join("=")));
      graphic.appendChild(ptr);
    });

    Object.keys(cells).forEach(function (key) {
      var idx = Number(key);
      if (idx < 0 || idx >= n) return;
      var x = PAD + idx * (CELL + GAP) + CELL / 2;
      var namesHere = cells[key];
      var color = COLORS[data.pointers[namesHere[0]].color] || "c-blue";
      var ptr = svg("g", { "class": "ptr " + color });
      ptr.appendChild(svg("line", { x1: x, y1: 64, x2: x, y2: 92 }));
      ptr.appendChild(svg("polygon", { points: (x - 4) + ",92 " + (x + 4) + ",92 " + x + ",99" }));
      ptr.appendChild(svg("text", { x: x, y: 114, "text-anchor": "middle" }, namesHere.join(",")));
      graphic.appendChild(ptr);
    });

    var view = state.root.querySelector(".px-viz__view");
    while (view.firstChild) view.removeChild(view.firstChild);
    view.appendChild(graphic);
    var focus = frame.ptr && frame.ptr.mid;
    if (focus !== undefined && focus !== null && n) {
      var fx = PAD + Number(focus) * (CELL + GAP) + CELL / 2;
      if (fx < view.scrollLeft + PAD) view.scrollLeft = Math.max(0, fx - PAD * 2);
      else if (fx > view.scrollLeft + view.clientWidth - PAD) view.scrollLeft = fx - view.clientWidth + PAD * 2;
    }
  }

  if (window.document$) window.document$.subscribe(initAll);
  else document.addEventListener("DOMContentLoaded", initAll);
})();
