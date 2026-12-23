"use strict";
(() => {
  const el = id => document.getElementById(id);
  const en = document.documentElement.lang === "en";
  const say = (cn, english) => en ? english : cn;
  const canonical = document.querySelector('link[rel="canonical"]').href;
  const initial = new URL(location.href);
  const source = initial.searchParams.get("from");
  const sources = ["github","plugin","cure","install","skill","share","issue","relay","readme","project","template","guide","bilibili","xiaohongshu","juejin","linuxdo","v2ex"];
  const channel = sources.includes(source) ? source : "guide";
  const modes = Array.from(document.querySelectorAll("[data-mode]"));
  const pages = new Map(modes.map(btn => [btn.dataset.mode, el(btn.dataset.mode)]));
  const incoming = ["share","relay","issue"].includes(channel) &&
    (pages.has(initial.hash.slice(1)) || pages.has(initial.searchParams.get("api")));
  const calls = el("calls"), results = el("results"), output = el("output");
  let selected, timer;

  function choose(name) {
    const article = pages.get(name);
    selected = name;
    for (const btn of modes) btn.setAttribute("aria-pressed", String(btn.dataset.mode === name));
    el("key-calls").textContent = article.querySelector("[data-call]").textContent;
    el("key-results").textContent = article.querySelector("[data-result]").textContent;
    el("hint").textContent = article.querySelector(".advice").textContent;
    el("view").href = "#" + name;
    const other = new URL(el("locale").href);
    other.hash = "";
    other.search = "";
    if (sources.includes(source)) other.searchParams.set("from", channel);
    other.searchParams.set("api", name);
    el("locale").href = other.href;
  }

  function clearOutput() {
    output.replaceChildren();
    output.removeAttribute("data-state");
  }
  function show(title, details, state) {
    clearOutput();
    output.dataset.state = state;
    const heading = document.createElement("strong");
    heading.textContent = title;
    output.append(heading);
    for (const line of details) {
      const row = document.createElement("p");
      row.textContent = line;
      output.append(row);
    }
  }
  function frequencies(text) {
    if (text.length > 20000) return null;
    const ids = text.split(/[\s,，]+/u).filter(Boolean);
    if (ids.length > 200 || ids.some(id => id.length > 128 || !/^[a-zA-Z0-9_.:-]+$/.test(id))) return null;
    const count = new Map();
    for (const id of ids) count.set(id, (count.get(id) || 0) + 1);
    return count;
  }
  function check() {
    const a = frequencies(calls.value), b = frequencies(results.value);
    if (!a || !b) {
      show(say("请只输入脱敏 ID", "Enter redacted IDs only"), [say("每列最多 200 项。每项最多 128 个字符，只用英文字母、数字和 _ . : -。", "Up to 200 IDs per list, 128 characters per ID. Use letters A–Z, digits and _ . : - only.")], "problem");
      return;
    }
    if (!a.size && !b.size) {
      show(say("先填入一组 ID，或载入示例。","Enter IDs or load the example first."), [], "problem");
      return;
    }
    const absent = (x,y) => [...x.keys()].filter(id => !y.has(id));
    const repeats = x => [...x].filter(([,n]) => n > 1).map(([id,n]) => id + " × " + n);
    const rows = [
      [say("缺少结果","Missing results"),absent(a,b)],
      [say("没有对应调用","Unmatched results"),absent(b,a)],
      [say("重复调用 ID","Duplicate call IDs"),repeats(a)],
      [say("重复结果","Duplicate results"),repeats(b)]
    ].filter(([,ids]) => ids.length);
    if (!rows.length) {
      show(say(a.size + " 组 ID 均一一对应",a.size + (a.size === 1 ? " matched pair" : " matched pairs")),
        [say("再检查消息顺序和对话上下文。","Check message order and conversation context next.")],"ok");
    } else {
      show(say("本轮 ID 未配齐","This turn has mismatches"),rows.map(([label,ids]) => label + " · " + ids.join(", ")),"problem");
    }
  }

  function publicReply(article) {
    const url = new URL(canonical);
    url.searchParams.set("from", incoming ? "relay" : "share");
    url.hash = article.id;
    const title = article.querySelector("h3").textContent;
    const text = article.querySelector(".advice").textContent + "\n" + say(
      "写入结果不明时，先核对操作记录再考虑重试。",
      "Check the outcome of any write before considering a retry."
    );
    return {title, text, url: url.href};
  }
  async function copy(article) {
    const reply = publicReply(article);
    const value = [reply.title,reply.text,"CyberHuaTuo · " + reply.url].join("\n");
    try {
      await navigator.clipboard.writeText(value);
      clearTimeout(timer);
      el("notice").textContent = say("已复制公开建议和链接","Advice and link copied");
      timer = setTimeout(() => { el("notice").textContent = ""; }, 3200);
    } catch {
      window.prompt(say("手动复制排查建议","Copy the public advice"), value);
    }
  }
  function modeUrl(name) {
    const url = new URL(location.href);
    url.search = "";
    url.hash = "";
    if (sources.includes(source)) url.searchParams.set("from", channel);
    url.searchParams.set("api", name);
    return url;
  }
  for (const button of modes) {
    button.addEventListener("click", () => {
      if (button.dataset.mode !== selected) clearOutput();
      choose(button.dataset.mode);
      history.replaceState(history.state, "", modeUrl(selected));
    });
  }
  for (const article of pages.values()) {
    const back = article.querySelector(".back");
    back.hidden = false;
    back.addEventListener("click", event => {
      event.preventDefault();
      if (article.id !== selected) clearOutput();
      choose(article.id);
      const url = modeUrl(selected);
      url.hash = "checker";
      history.pushState(null, "", url);
      el("checker").scrollIntoView();
      calls.focus({preventScroll: true});
    });
    const btn = article.querySelector(".copy-step");
    btn.hidden = false;
    btn.addEventListener("click", () => copy(article));
    const feedback = article.querySelector(".feedback");
    const url = new URL(feedback.href);
    url.searchParams.set("channel", channel);
    feedback.href = url.href;
  }
  function restoreMode() {
    const url = new URL(location.href);
    const hash = url.hash.slice(1);
    const api = url.searchParams.get("api");
    const name = pages.has(hash) ? hash : pages.has(api) ? api : "chat";
    if (name !== selected) {
      clearOutput();
      choose(name);
    }
  }
  restoreMode();
  window.addEventListener("popstate", restoreMode);
  window.addEventListener("hashchange", restoreMode);
  for (const input of [calls, results]) input.addEventListener("input",clearOutput);
  el("example").addEventListener("click", () => {
    calls.value = "call_A\ncall_B";
    results.value = "call_A\ncall_A";
    check();
  });
  el("clear").addEventListener("click", () => {
    calls.value = results.value = "";
    clearOutput();
    calls.focus();
  });
  el("run").addEventListener("click",check);
  el("copy").addEventListener("click",() => copy(pages.get(selected)));
  if (navigator.share) {
    el("send").hidden = false;
    el("send").addEventListener("click",async () => {
      const article = pages.get(selected);
      try { await navigator.share(publicReply(article)); }
      catch (error) { if (error.name !== "AbortError") await copy(article); }
    });
  }
  el("checker").hidden = false;
})();
