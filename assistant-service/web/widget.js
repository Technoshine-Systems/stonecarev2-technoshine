/* Technoshine AI Assistant - floating chat widget.
 * Embed on any page:  <script src="https://YOUR-HOST/web/widget.js" data-api="https://YOUR-HOST" defer></script>
 * Optional attributes: data-privacy-url (default: the privacy page served next to this file), data-color
 */
(function () {
  "use strict";
  var script = document.currentScript;
  var API = (script && script.getAttribute("data-api")) || "";
  var COLOR = script && script.getAttribute("data-color");
  var base = script && script.src ? script.src.replace(/widget\.js.*$/, "") : "/web/";
  var PRIVACY_URL = (script && script.getAttribute("data-privacy-url")) || (base + "privacy.html");

  var css = document.createElement("link");
  css.rel = "stylesheet"; css.href = base + "widget.css"; document.head.appendChild(css);

  var sid;
  try { sid = localStorage.getItem("tsa_sid"); } catch (e) {}
  if (!sid) {
    sid = "s" + Math.random().toString(36).slice(2) + Date.now().toString(36);
    try { localStorage.setItem("tsa_sid", sid); } catch (e) {}
  }

  var ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/><circle cx="9" cy="12" r=".6"/><circle cx="12.5" cy="12" r=".6"/><circle cx="16" cy="12" r=".6"/></svg>';
  var SEND = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 2 11 13"/><path d="M22 2 15 22l-4-9-9-4z"/></svg>';

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text; // always textContent: never inject server/user text as HTML
    return n;
  }

  var root = el("div", "tsa-root");
  if (COLOR) root.style.setProperty("--tsa-primary", COLOR);
  root.setAttribute("role", "region");
  root.setAttribute("aria-label", "Technoshine AI assistant");

  var teaser = el("div", "tsa-teaser", "Hi! Need help? 👋");
  var launcher = el("button", "tsa-launcher");
  launcher.setAttribute("aria-label", "Open Technoshine AI assistant");
  launcher.innerHTML = ICON;

  var win = el("div", "tsa-window");
  win.setAttribute("role", "dialog");
  win.setAttribute("aria-label", "Chat with Technoshine AI assistant");
  var head = el("div", "tsa-head");
  var av = el("div", "tsa-avatar"); av.innerHTML = ICON;
  var title = el("div", "tsa-title", "Technoshine AI Assistant");
  title.appendChild(el("small", null, "Ask me about our products"));
  var minBtn = el("button", null, "–"); minBtn.setAttribute("aria-label", "Minimize chat");
  var closeBtn = el("button", null, "✕"); closeBtn.setAttribute("aria-label", "Close chat and clear conversation");
  head.append(av, title, minBtn, closeBtn);

  var msgs = el("div", "tsa-msgs");
  msgs.setAttribute("aria-live", "polite");

  var foot = el("form", "tsa-foot");
  var input = el("input");
  input.type = "text"; input.placeholder = "Type your question…"; input.maxLength = 500;
  input.setAttribute("aria-label", "Your message"); input.autocomplete = "off";
  var send = el("button", "tsa-btn tsa-send"); send.type = "submit"; send.innerHTML = SEND;
  send.setAttribute("aria-label", "Send");
  foot.append(input, send);

  var priv = el("div", "tsa-privacy");
  priv.append("Conversations may be stored to improve service. ");
  var pl = el("a", null, "Privacy notice"); pl.href = PRIVACY_URL; pl.target = "_blank"; pl.rel = "noopener";
  priv.appendChild(pl);

  win.append(head, msgs, foot, priv);
  root.append(teaser, win, launcher);
  document.body.appendChild(root);

  var started = false, busy = false, longReply = false;

  function scroll() { msgs.scrollTop = msgs.scrollHeight; }
  function addMsg(text, who, link) {
    var m = el("div", "tsa-msg " + who, text);
    if (link && /^(#|\/|https?:\/\/|mailto:)/.test(link)) {
      m.appendChild(document.createElement("br"));
      var a = el("a", null, link.indexOf("mailto:") === 0 ? "Send email →" : "View more →"); a.href = link;
      if (link.charAt(0) === "#") a.addEventListener("click", function () { if (window.innerWidth <= 480) setOpen(false); });
      else if (link.indexOf("mailto:") !== 0) { a.target = "_blank"; a.rel = "noopener"; }
      m.appendChild(a);
    }
    msgs.appendChild(m);
    // A long answer should open at its first line, not at its tail.
    longReply = who === "bot" && m.offsetHeight > msgs.clientHeight * 0.6;
    if (longReply) msgs.scrollTop = m.offsetTop - 10; else scroll();
    return m;
  }
  function addChips(items, onPick) {
    var wrap = el("div", "tsa-chips");
    items.forEach(function (it) {
      var b = el("button", "tsa-chip", it.label || it); b.type = "button";
      b.addEventListener("click", function () { wrap.remove(); onPick(it.text || it); });
      wrap.appendChild(b);
    });
    msgs.appendChild(wrap); if (!longReply) scroll();
  }
  function typing(on) {
    var t = msgs.querySelector(".tsa-typing");
    if (on && !t) { t = el("div", "tsa-msg bot tsa-typing"); t.innerHTML = "<i></i><i></i><i></i>"; msgs.appendChild(t); scroll(); }
    if (!on && t) t.remove();
  }

  function post(path, body) {
    body.session_id = sid;
    return fetch(API + path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) })
      .then(function (r) { return r.json().then(function (j) { return { status: r.status, body: j }; }); });
  }

  function setOpen(open) {
    root.classList.toggle("tsa-open", open);
    if (open) teaser.style.display = "none";
    launcher.setAttribute("aria-label", open ? "Minimize Technoshine AI assistant" : "Open Technoshine AI assistant");
    if (open) {
      if (!started) { started = true; start(); post("/api/event", { name: "chat_opened" }).catch(function () {}); }
      setTimeout(function () { input.focus(); }, 50);
    }
  }

  function start() {
    fetch(API + "/api/config").then(function (r) { return r.json(); }).then(function (c) {
      addMsg(c.reply, "bot");
      addChips(c.suggestions, ask);
    }).catch(function () {
      addMsg("Hello! Welcome to Technoshine. I'm your AI assistant. How can I help you today?", "bot");
    });
  }

  function ask(text) {
    if (busy || !text.trim()) return;
    busy = true;
    addMsg(text, "user"); typing(true);
    post("/api/chat", { message: text, page: location.pathname }).then(function (res) {
      typing(false);
      if (res.status !== 200) { addMsg(res.body.error || "Sorry, something went wrong. Please try again.", "bot"); return; }
      var b = res.body;
      addMsg(b.reply, "bot", b.link);
      if (b.actions && b.actions.length) {
        var quote = b.actions[0] === "open_inquiry_quote";
        addChips([{ label: quote ? "Request a quotation" : "Talk to our team", text: "" }], function () { showForm(quote); });
      }
      if (b.follow_ups && b.follow_ups.length) addChips(b.follow_ups, ask);
      if (b.answered) addRating();
    }).catch(function () {
      typing(false);
      addMsg("I can't connect right now. Please try again in a moment or use the contact section of this page.", "bot");
    }).then(function () { busy = false; });
  }

  function addRating() {
    msgs.querySelectorAll(".tsa-rate").forEach(function (n) { n.remove(); });
    var r = el("div", "tsa-rate", "Was this helpful? ");
    [["👍", 1], ["👎", 0]].forEach(function (p) {
      var b = el("button", null, p[0]); b.type = "button"; b.setAttribute("aria-label", p[1] ? "Helpful" : "Not helpful");
      b.addEventListener("click", function () {
        post("/api/feedback", { rating: p[1] }).catch(function () {});
        r.textContent = "Thanks for your feedback!";
        if (!p[1]) addChips([{ label: "Talk to our team", text: "" }], function () { showForm(false); });
      });
      r.appendChild(b);
    });
    msgs.appendChild(r); if (!longReply) scroll();
  }

  function field(label, name, type, opts) {
    var wrap = el("label", null, label);
    var inp = type === "textarea" ? el("textarea") : el("input");
    if (type !== "textarea") inp.type = type;
    inp.name = name; inp.maxLength = (opts && opts.max) || 100;
    if (opts && opts.placeholder) inp.placeholder = opts.placeholder;
    if (opts && opts.autocomplete) inp.autocomplete = opts.autocomplete;
    wrap.appendChild(inp);
    var err = el("div", "tsa-err"); err.hidden = true; wrap.appendChild(err);
    return { wrap: wrap, input: inp, err: err };
  }

  function showForm(isQuote) {
    var f = el("form", "tsa-form"); f.noValidate = true;
    f.appendChild(el("h4", null, isQuote ? "Request a quotation" : "Send us your inquiry"));
    var name = field("Your name *", "name", "text", { autocomplete: "name" });
    var email = field("Email", "email", "email", { max: 254, autocomplete: "email" });
    var phone = field("Phone", "phone", "tel", { max: 25, autocomplete: "tel" });
    var service = field("Product needed", "service", "text", { placeholder: "e.g. product name or code (T-MG1)", max: 100 });
    var details = field("Project details / requirements *", "details", "textarea", { max: 2000 });
    var hp = el("div", "tsa-hp"); hp.setAttribute("aria-hidden", "true");
    var hpi = el("input"); hpi.type = "text"; hpi.name = "website"; hpi.tabIndex = -1; hpi.autocomplete = "off"; hp.appendChild(hpi);
    var consentWrap = el("label", "tsa-consent");
    var cb = el("input"); cb.type = "checkbox";
    var ct = el("span"); ct.append("I agree that Technoshine may use these details to respond to my inquiry. ");
    var pl2 = el("a", null, "Privacy notice"); pl2.href = PRIVACY_URL; pl2.target = "_blank"; pl2.rel = "noopener"; ct.appendChild(pl2);
    consentWrap.append(cb, ct);
    var formErr = el("div", "tsa-err"); formErr.hidden = true;
    var row = el("div", "tsa-row");
    var submit = el("button", "tsa-btn", "Send"); submit.type = "submit";
    var cancel = el("button", "tsa-btn sec", "Cancel"); cancel.type = "button";
    row.append(submit, cancel);
    f.append(name.wrap, email.wrap, phone.wrap, service.wrap, details.wrap, hp, consentWrap, formErr, row);
    msgs.appendChild(f); scroll(); name.input.focus();

    cancel.addEventListener("click", function () { f.remove(); addMsg("No problem! Is there anything else I can help with?", "bot"); });
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      [name, email, phone, service, details].forEach(function (x) { x.err.hidden = true; });
      formErr.hidden = true; submit.disabled = true;
      post("/api/inquiry", {
        name: name.input.value, email: email.input.value, phone: phone.input.value, service: service.input.value,
        details: details.input.value, consent: cb.checked, website: hpi.value, is_quote: !!isQuote
      }).then(function (res) {
        submit.disabled = false;
        if (res.body.ok) { f.remove(); addMsg(res.body.message, "bot"); return; }
        var errs = res.body.errors || {};
        ["name", "email", "phone", "details"].forEach(function (k) {
          var t = { name: name, email: email, phone: phone, details: details }[k];
          if (errs[k]) { t.err.textContent = errs[k]; t.err.hidden = false; }
        });
        var general = errs.contact || errs.consent || errs.spam || res.body.error;
        if (general) { formErr.textContent = general; formErr.hidden = false; }
      }).catch(function () {
        submit.disabled = false; formErr.textContent = "Couldn't send right now. Please try again."; formErr.hidden = false;
      });
    });
  }

  launcher.addEventListener("click", function () { setOpen(!root.classList.contains("tsa-open")); });
  teaser.addEventListener("click", function () { setOpen(true); });
  minBtn.addEventListener("click", function () { setOpen(false); });
  closeBtn.addEventListener("click", function () {
    msgs.textContent = ""; started = false; busy = false; setOpen(false);
  });
  foot.addEventListener("submit", function (e) {
    e.preventDefault(); var v = input.value; input.value = ""; ask(v);
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && root.classList.contains("tsa-open")) setOpen(false);
  });

  // Welcome teaser shortly after page load (plan section 2), hidden after a while.
  setTimeout(function () { if (!root.classList.contains("tsa-open")) teaser.style.display = "block"; }, 1500);
  teaser.style.display = "none";
  setTimeout(function () { teaser.style.display = "none"; }, 12000);
})();
