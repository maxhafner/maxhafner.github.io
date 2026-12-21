// Picture strip on the home page. It does not move by itself. Visitors scroll it
// with a trackpad, by swiping, or by dragging with the mouse. The pictures are
// there three times; when the middle set scrolls too far to one side, the strip
// jumps back by one set width, so it never reaches an end.
(function () {
  const strip = document.querySelector(".strip");
  if (!strip) return;
  const sets = strip.querySelectorAll(".set");
  if (sets.length !== 3) return;
  let dragging = false, moved = false, dragX = 0, dragStart = 0;

  function setWidth() {
    return sets[1].firstElementChild.offsetLeft - sets[0].firstElementChild.offsetLeft;
  }
  function wrap() {
    const w = setWidth();
    if (w <= 0) return;
    if (strip.scrollLeft < w * 0.5) { strip.scrollLeft += w; dragStart += w; }
    else if (strip.scrollLeft > w * 1.5) { strip.scrollLeft -= w; dragStart -= w; }
  }
  function start() { strip.scrollLeft = setWidth(); }
  if (document.readyState === "complete") start(); else window.addEventListener("load", start);
  window.addEventListener("resize", wrap);
  strip.addEventListener("scroll", wrap, { passive: true });

  strip.addEventListener("mousedown", (e) => {
    dragging = true; moved = false; dragX = e.clientX; dragStart = strip.scrollLeft;
    e.preventDefault();
  });
  window.addEventListener("mousemove", (e) => {
    if (!dragging) return;
    const dx = e.clientX - dragX;
    if (Math.abs(dx) > 4 && !moved) { moved = true; strip.classList.add("dragging"); }
    if (moved) strip.scrollLeft = dragStart - dx;
  });
  window.addEventListener("mouseup", () => { dragging = false; strip.classList.remove("dragging"); });
  // A drag should not count as a click on a picture.
  strip.addEventListener("click", (e) => { if (moved) { e.preventDefault(); moved = false; } }, true);
})();
