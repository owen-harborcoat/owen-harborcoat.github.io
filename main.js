// Terminal typing effect for the whoami command.
// Types the command character by character, then reveals the output blocks
// with a staggered fade so the page reads like a session being replayed.
// Users who prefer reduced motion get the full content immediately, and
// with JavaScript disabled nothing is ever hidden (all hiding is done here,
// never in CSS), so the page stays readable in every case.

(function () {
  "use strict";

  var typed = document.querySelector(".typed");
  var text = typed ? typed.getAttribute("data-text") : "";

  var reduceMotion =
    typeof window.matchMedia === "function" &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  if (reduceMotion) {
    // No typewriter, no stagger: show the command and all blocks at once.
    if (typed) typed.textContent = text;
    return;
  }

  var i = 0;

  function type() {
    if (!typed) return;
    if (i <= text.length) {
      typed.textContent = text.slice(0, i);
      i++;
      setTimeout(type, 90 + Math.random() * 80);
    } else {
      reveal(0);
    }
  }

  var blocks = Array.prototype.slice.call(document.querySelectorAll(".block"));
  blocks.forEach(function (b) {
    b.style.opacity = "0";
    b.style.transform = "translateY(6px)";
    b.style.transition = "opacity 0.45s ease, transform 0.45s ease";
  });
  // Keep the first block visible immediately so the typing is seen.
  if (blocks[0]) {
    blocks[0].style.opacity = "1";
    blocks[0].style.transform = "none";
  }

  function reveal(n) {
    if (n >= blocks.length) return;
    blocks[n].style.opacity = "1";
    blocks[n].style.transform = "none";
    setTimeout(function () {
      reveal(n + 1);
    }, 220);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", type);
  } else {
    type();
  }
})();
