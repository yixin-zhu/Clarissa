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

if (article) {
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
  const place = saved("place");
  if (place && /^letters\/V\d{2}-(?:L\d{3}|Front)\.html(?:#p\d+)?$/.test(place)
      && [...catalogue.querySelectorAll("a")].some(link => link.getAttribute("href") === place.split("#")[0])) {
    start.href = place;
    start.textContent = "继续阅读";
  }
}
