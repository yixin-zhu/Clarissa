"use strict";

const prefix = "clarissa.reader.";
function saved(key) {
  try { return localStorage.getItem(prefix + key); } catch { return null; }
}
function remember(key, value) {
  try { localStorage.setItem(prefix + key, value); } catch { /* Storage is optional. */ }
}

const root = document.documentElement;
const article = document.querySelector("article");
root.dataset.theme = saved("theme") === "night" ? "night" : "day";
const sizes = ["small", "normal", "large", "wide"];
root.dataset.size = sizes.includes(saved("size")) ? saved("size") : "normal";

function enableNotePreviews(refs) {
  const preview = document.createElement("span");
  preview.id = "note-preview";
  preview.setAttribute("role", "region");
  preview.tabIndex = 0;
  let active;
  let delay;

  function close() {
    clearTimeout(delay);
    if (!active) return;
    active.setAttribute("aria-expanded", "false");
    active.removeAttribute("aria-describedby");
    preview.remove();
    active = null;
  }

  function position() {
    if (!active) return;
    const ref = active.getBoundingClientRect();
    if (ref.bottom <= 0 || ref.top >= innerHeight || !ref.width) return close();
    const gap = 4;
    const margin = 8;
    const left = Math.min(ref.left, document.documentElement.clientWidth - preview.offsetWidth - margin);
    const below = ref.bottom + gap;
    const top = below + preview.offsetHeight <= innerHeight - margin ? below : ref.top - gap - preview.offsetHeight;
    preview.style.left = Math.max(margin, left) + "px";
    preview.style.top = Math.max(margin, top) + "px";
  }

  function open(ref, note) {
    clearTimeout(delay);
    if (active === ref) return;
    close();
    const english = !!ref.closest(".original");
    const selector = english ? ".original > p" : ".passage > p";
    const paragraphs = [...note.querySelectorAll(selector)].map(p => {
      const line = document.createElement("span");
      for (const child of p.childNodes) line.append(child.cloneNode(true));
      for (const link of line.querySelectorAll("a[title]")) {
        if (link.textContent === "同上") link.textContent = link.title;
      }
      return line;
    });
    preview.replaceChildren(...paragraphs);
    preview.lang = english ? "en" : "zh-CN";
    preview.setAttribute("aria-label", ref.getAttribute("aria-label"));
    ref.after(preview);
    preview.scrollTop = 0;
    active = ref;
    ref.setAttribute("aria-expanded", "true");
    ref.setAttribute("aria-describedby", preview.id);
    position();
  }

  function leave() {
    clearTimeout(delay);
    delay = setTimeout(() => {
      if (active && !active.parentElement.contains(document.activeElement)
          && !active.matches(":hover") && !preview.matches(":hover")) close();
    }, 180);
  }

  for (const ref of refs) {
    const note = document.getElementById(ref.hash.slice(1))?.closest("li");
    if (!note) continue;
    ref.setAttribute("aria-expanded", "false");
    ref.addEventListener("pointerenter", event => {
      if (event.pointerType !== "touch") open(ref, note);
    });
    ref.addEventListener("pointerleave", leave);
    ref.addEventListener("focus", () => open(ref, note));
    ref.parentElement.addEventListener("focusout", leave);
    ref.addEventListener("click", event => {
      if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
      event.preventDefault();
      open(ref, note);
    });
    ref.removeAttribute("title");
  }
  preview.addEventListener("pointerenter", () => clearTimeout(delay));
  preview.addEventListener("pointerleave", leave);
  document.addEventListener("pointerdown", event => {
    if (active && !active.parentElement.contains(event.target)) close();
  });
  document.addEventListener("keydown", event => {
    if (active && event.key === "Escape") {
      if (preview.contains(document.activeElement)) active.focus({preventScroll: true});
      close();
    }
  });
  window.addEventListener("resize", position);
  window.addEventListener("scroll", position, {passive: true});
}

if (article) {
  const refs = article.querySelectorAll(".note-ref");
  if (refs.length) enableNotePreviews(refs);
  const size = document.querySelector("#size");
  const night = document.querySelector("#night");
  const bilingual = document.querySelector("#bilingual");
  size.value = root.dataset.size;
  night.checked = root.dataset.theme === "night";
  bilingual.checked = saved("bilingual") === "true";
  root.classList.toggle("bilingual", bilingual.checked);
  size.addEventListener("change", () => remember("size", root.dataset.size = size.value));
  night.addEventListener("change", () => remember("theme", root.dataset.theme = night.checked ? "night" : "day"));
  bilingual.addEventListener("change", () => {
    root.classList.toggle("bilingual", bilingual.checked);
    remember("bilingual", String(bilingual.checked));
  });
  document.querySelector(".reader-tools").hidden = false;

  const passages = [...article.querySelectorAll(".passage")];
  const savePlace = () => {
    const top = window.innerHeight * 0.3;
    const current = passages.find(p => p.getBoundingClientRect().bottom > top) || passages.at(-1);
    remember("place", document.body.dataset.letter + (current ? "#" + current.id : ""));
  };
  let timer;
  window.addEventListener("scroll", () => {
    clearTimeout(timer);
    timer = setTimeout(savePlace, 160);
  }, {passive: true});
  window.addEventListener("pageshow", savePlace);
  window.addEventListener("pagehide", savePlace);
} else {
  const catalogue = document.querySelector("#catalogue");
  const start = document.querySelector("#start");
  const firstPage = start.getAttribute("href");
  const firstLabel = start.textContent;
  const pages = new Set([...catalogue.querySelectorAll("a")].map(link => link.getAttribute("href")));
  function updateStart() {
    const place = saved("place") || "";
    const match = /^([^#]+)(?:#p\d+)?$/.exec(place);
    const canResume = match && pages.has(match[1]);
    start.setAttribute("href", canResume ? place : firstPage);
    start.textContent = canResume ? "继续阅读" : firstLabel;
  }
  window.addEventListener("pageshow", updateStart);
}
