"use strict";
const source = new URL(location.href).searchParams.get("from");
const known = ["github", "plugin", "bilibili", "xiaohongshu", "juejin", "linuxdo", "v2ex", "share", "issue", "relay", "readme", "template", "project", "install", "cure", "skill", "guide"];
const channel = known.includes(source) ? source : "direct";
function setSourceLinks() {
  if (channel === "direct") return;
  for (const link of document.querySelectorAll("[data-clinic]")) {
    const url = new URL(link.href);
    if (url.origin !== location.origin) continue;
    url.searchParams.set("from", channel);
    link.href = url.href;
  }
}
setSourceLinks();

const notice = document.getElementById("notice");
let timer;
function status(message) {
  clearTimeout(timer);
  notice.textContent = message;
  timer = setTimeout(() => { notice.textContent = ""; }, 3500);
}
function select(group, current) {
  for (const item of group) item.setAttribute("aria-pressed", String(item === current));
}
async function copy(value, element) {
  try {
    await navigator.clipboard.writeText(value);
    status(element?.id === "message" ? "已复制建议，粘贴前可以修改" : "已复制");
  } catch {
    if (element) {
      if (element.hidden) {
        window.prompt("手动复制内容", value);
        return;
      }
      const details = element.closest("details");
      if (details) details.open = true;
      const selection = window.getSelection();
      const range = document.createRange();
      range.selectNodeContents(element);
      selection.removeAllRanges();
      selection.addRange(range);
      status("内容已选中，请手动复制");
    } else {
      window.prompt("复制链接", value);
    }
  }
}
for (const btn of document.querySelectorAll("[data-copy]")) {
  btn.addEventListener("click", () => {
    const el = document.getElementById(btn.dataset.copy);
    copy(el.textContent, el);
  });
}

if (document.body.dataset.case) setupCase();

function setupCase() {
  const finding = document.getElementById("finding");
  const options = document.querySelectorAll("[data-stage]");
  const results = document.querySelectorAll("[data-result]");
  const reply = document.getElementById("reply");
  const draft = document.getElementById("draft");
  const canonical = document.querySelector('link[rel="canonical"]').href;
  const choices = new Map();
  for (const button of options) {
    const stage = button.dataset.stage;
    const template = document.getElementById("choice-" + stage);
    const content = document.createDocumentFragment();
    if (template) content.append(template.content.cloneNode(true));
    else for (const node of finding.childNodes) content.append(node.cloneNode(true));
    choices.set(stage, content);
  }
  const initial = document.querySelector('[data-stage][aria-pressed="true"]');
  const requested = new URL(location.href).searchParams.get("stage");
  const sharedVisit = choices.has(requested) && ["share", "issue", "relay"].includes(channel);
  const scene = document.getElementById("scene");
  const preview = document.getElementById("message");
  const language = document.getElementById("language");
  const target = document.getElementById("target");
  const send = document.getElementById("share");
  let selected = initial;

  function shareUrl(destination) {
    const url = new URL(canonical);
    url.searchParams.set("from", sharedVisit ? "relay" : destination);
    url.searchParams.set("stage", selected.dataset.stage);
    url.hash = "diagnosis";
    return url.href;
  }
  function updateMessage() {
    const english = language.value === "en";
    const lines = JSON.parse(selected.dataset.advice);
    const [title, first, follow] = lines.slice(english ? 3 : 0);
    const label = english ? "CyberHuaTuo · Troubleshooting steps (中文)" : "赛博华佗 · 查看排查步骤";
    const isIssue = target.value === "issue";
    const url = shareUrl(isIssue ? "issue" : "share");
    document.querySelector(".transfer [data-copy]").textContent = isIssue ? "复制 Issue 回复" : "复制给同事";
    const body = title + "\n" + first + "\n" + follow;
    preview.textContent = isIssue
      ? "**" + title + "**\n\n" + first + "\n\n" + follow + "\n\n[" + label + "](" + url + ")"
      : body + "\n" + label + " " + url;
    return {title, text: first + "\n" + follow, url};
  }
  function choose(button) {
    selected = button;
    select(options, button);
    finding.replaceChildren(choices.get(button.dataset.stage).cloneNode(true));
    setSourceLinks();
    select(results, null);
    reply.hidden = true;
    draft.textContent = "";
    scene.textContent = button.textContent.trim();
    scene.parentElement.hidden = false;
    updateMessage();
  }
  function restoreChoice() {
    const stage = new URL(location.href).searchParams.get("stage");
    choose(Array.from(options).find(item => item.dataset.stage === stage) || initial);
  }
  for (const btn of options) {
    btn.addEventListener("click", () => {
      if (selected !== btn) choose(btn);
      const url = new URL(location.href);
      url.search = "";
      if (channel !== "direct") url.searchParams.set("from", channel);
      url.searchParams.set("stage", btn.dataset.stage);
      url.hash = "diagnosis";
      if (location.href !== url.href) history.replaceState(history.state, "", url);
      if (matchMedia("(max-width:760px)").matches) {
        document.querySelector(".prescription").scrollIntoView({block: "start"});
      }
    });
  }
  restoreChoice();
  if (choices.has(requested)) document.getElementById("diagnosis").classList.add("linked");
  window.addEventListener("popstate", () => {
    const stage = new URL(location.href).searchParams.get("stage");
    if ((choices.has(stage) ? stage : initial.dataset.stage) !== selected.dataset.stage) restoreChoice();
  });
  language.addEventListener("change", updateMessage);
  target.addEventListener("change", updateMessage);
  document.getElementById("copy-link").addEventListener("click", () => copy(shareUrl("share")));
  if (!navigator.share) send.hidden = true;
  send.addEventListener("click", async () => {
    const message = updateMessage();
    if (navigator.share) {
      try {
        await navigator.share(message);
        return;
      } catch (error) {
        if (error.name === "AbortError") return;
      }
    }
    await copy(message.url);
  });
  document.getElementById("handoff").hidden = false;
  for (const btn of results) {
    btn.addEventListener("click", () => {
      select(results, btn);
      const step = document.querySelector('[data-stage][aria-pressed="true"]');
      const caseId = document.body.dataset.case;
      const outcome = btn.textContent + " (" + btn.dataset.result + ")";
      const url = new URL("https://github.com/JinNing6/CyberHuaTuo-Plugin/issues/new");
      url.search = new URLSearchParams({
        template: "01-clinic-feedback.yml",
        title: "[Clinic feedback] " + caseId + " / " + btn.dataset.result,
        prescription: caseId,
        outcome,
        stage: step.textContent.trim(),
        channel
      });
      document.getElementById("form").href = url.href;
      draft.textContent = [
        "[" + caseId + "] " + outcome,
        "场景  " + step.textContent,
        "环境  " + document.body.dataset.env,
        "复查  我试了 ___，观察到 ___",
        "来源  " + channel
      ].join("\n");
      reply.hidden = false;
      status("反馈草稿已生成，仅在此页可见");
    });
  }
}
