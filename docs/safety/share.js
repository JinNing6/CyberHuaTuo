"use strict";
(() => {
  const el = id => document.getElementById(id);
  let timer;
  const feed = document.querySelector('link[rel="alternate"]').href;
  const copy = (button, content, success) => {
    button.hidden = false;
    button.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(content);
        clearTimeout(timer);
        el("notice").textContent = success;
        timer = setTimeout(() => { el("notice").textContent = ""; }, 2600);
      } catch {
        window.prompt("请手动复制", content);
      }
    });
  };
  copy(el("copy"), el("text").content.textContent.trim(), "已复制本期摘要和固定链接");
  copy(el("copy-feed"), feed, "已复制 Atom 订阅地址");
  const date = document.querySelector("time[datetime]");
  if (Date.now() - Date.parse(date.dateTime) > 36 * 3600000) {
    el("age").hidden = false;
    el("age").textContent = "你正在阅读 " + date.textContent + " 的存档。处理当前项目时，请核对最新公告。";
  }
})();
