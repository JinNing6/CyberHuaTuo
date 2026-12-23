"use strict";
const source = new URL(location.href).searchParams.get("from");
const known = ["github", "plugin", "bilibili", "xiaohongshu", "juejin", "linuxdo", "v2ex", "share"];
const origin = known.includes(source) ? source : "direct";
function setSourceLinks() {
  if (origin === "direct") return;
  for (const link of document.querySelectorAll("[data-clinic]")) {
    const url = new URL(link.href);
    if (url.origin !== location.origin) continue;
    url.searchParams.set("from", origin);
    link.href = url.href;
  }
}
setSourceLinks();

if (document.body.dataset.case) setupCase();

function setupCase() {
  const finding = document.getElementById("finding");
  const options = document.querySelectorAll("[data-stage]");
  const results = document.querySelectorAll("[data-result]");
  const reply = document.getElementById("reply");
  const draft = document.getElementById("draft");
  const notice = document.getElementById("notice");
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
  let timer;
  function status(message) {
    clearTimeout(timer);
    notice.textContent = message;
    timer = setTimeout(() => { notice.textContent = ""; }, 3500);
  }
  function select(group, current) {
    for (const item of group) item.setAttribute("aria-pressed", String(item === current));
  }
  for (const btn of options) {
    btn.addEventListener("click", () => {
      if (btn.getAttribute("aria-pressed") === "true") return;
      select(options, btn);
      finding.replaceChildren(choices.get(btn.dataset.stage).cloneNode(true));
      setSourceLinks();
      select(results, null);
      reply.hidden = true;
      draft.textContent = "";
    });
  }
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
        channel: origin
      });
      document.getElementById("form").href = url.href;
      draft.textContent = [
        "[" + caseId + "] " + outcome,
        "场景  " + step.textContent,
        "环境  " + document.body.dataset.env,
        "复查  我试了 ___，观察到 ___",
        "来源  " + origin
      ].join("\n");
      reply.hidden = false;
      status("反馈草稿已生成，仅在此页可见");
    });
  }
  async function copy(value, element) {
    try {
      await navigator.clipboard.writeText(value);
      status("已复制");
    } catch {
      if (element) {
        const selection = window.getSelection();
        const range = document.createRange();
        range.selectNodeContents(element);
        selection.removeAllRanges();
        selection.addRange(range);
        status("内容已选中，请手动复制");
      } else {
        window.prompt("复制病例链接", value);
      }
    }
  }
  for (const btn of document.querySelectorAll("[data-copy]")) {
    btn.addEventListener("click", () => {
      const el = document.getElementById(btn.dataset.copy);
      copy(el.textContent, el);
    });
  }
  document.getElementById("share").addEventListener("click", async () => {
    const url = canonical + "?from=share";
    if (navigator.share) {
      try {
        await navigator.share({ title: document.title, url });
        return;
      } catch (error) {
        if (error.name === "AbortError") return;
      }
    }
    await copy(url);
  });
}
