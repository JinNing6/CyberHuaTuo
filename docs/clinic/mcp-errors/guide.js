"use strict";
const englishGuide = document.querySelector('link[rel="canonical"]').href;
const incoming = ["share", "issue", "relay"].includes(channel)
  && Array.from(document.querySelectorAll(".steps section")).some(step => "#" + step.id === location.hash);
for (const step of document.querySelectorAll(".steps section")) {
  const button = step.querySelector("button");
  const title = step.querySelector("h3").textContent;
  button.setAttribute("aria-label", "Copy reply for " + title);
  button.hidden = false;
  button.addEventListener("click", async () => {
    const url = new URL(englishGuide);
    url.searchParams.set("from", incoming ? "relay" : "share");
    url.hash = step.id;
    const text = "MCP · " + title + "\n" + step.querySelector("p").textContent + "\n" + url.href;
    try {
      await navigator.clipboard.writeText(text);
      status("Reply copied. You can edit it before sending.");
    } catch {
      window.prompt("Copy this reply", text);
    }
  });
}
for (const link of document.querySelectorAll("[data-outcome]")) {
  const url = new URL(link.href);
  if (channel !== "direct") url.searchParams.set("channel", channel);
  link.href = url.href;
}
