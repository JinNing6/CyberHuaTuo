"use strict";
const finding = document.getElementById("finding");
const options = document.querySelectorAll("[data-stage]");
const results = document.querySelectorAll("[data-result]");
const reply = document.getElementById("reply");
const draft = document.getElementById("draft");
const notice = document.getElementById("notice");
const canonical = document.querySelector('link[rel="canonical"]').href;
const choices = {
  close: finding.innerHTML,
  pool: `<h3>看连接池把清理交给了谁</h3>
    <p>从首次借出连接的位置开始，追到回收、重连或淘汰的入口。若子任务创建了会话，父任务却统一关闭它，先把生命周期收回到一个常驻任务中。</p>
    <pre><code>async with session_context() as session:
    await serve_until_stopped(session, stop)
# 其他任务发出停止信号，等待拥有者退出</code></pre>
    <p class="fine">这是生命周期示意。先停止接收新请求，等待在途工作收尾，再验证正常回收、异常退出和取消三条路径。</p>`,
  init: `<h3>先找初始化阶段的第一条异常</h3>
    <p>如果没有拿到工具结果，关闭时的报错可能是次生异常。查看最早失败的一步，确认服务是否启动、握手是否成功、工具是否注册。</p>
    <pre><code>启动服务 → initialize → list_tools → call_tool</code></pre>
    <p class="fine">记录失败步骤和 SDK 版本。若只有超时或找不到工具，本页的关闭方式无法解释它。可<a href="https://github.com/JinNing6/CyberHuaTuo-Plugin/issues/new?template=00-agent-traceback-clinic.yml">提交脱敏报错</a>继续排查。</p>`
};
const source = new URL(location.href).searchParams.get("from");
const known = ["github", "plugin", "bilibili", "xiaohongshu", "juejin", "linuxdo", "v2ex", "share"];
const origin = known.includes(source) ? source : "direct";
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
    finding.innerHTML = choices[btn.dataset.stage];
    select(results, null);
    reply.hidden = true;
    draft.textContent = "";
  });
}
for (const btn of results) {
  btn.addEventListener("click", () => {
    select(results, btn);
    const step = document.querySelector('[data-stage][aria-pressed="true"]');
    draft.textContent = [
      "[mcp-cancel-scope-task-002] " + btn.textContent + " (" + btn.dataset.result + ")",
      "场景  " + step.textContent,
      "环境  Python ___ / mcp ___ / anyio ___",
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
