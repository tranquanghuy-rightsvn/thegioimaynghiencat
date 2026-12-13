/* Bài dự án (tools/project.py): carousel ảnh dự án - cuộn theo trang, ẩn nút khi đủ chỗ. */
(function () {
  document.querySelectorAll("[data-pj-carousel]").forEach(function (box) {
    var track = box.querySelector(".pj-track");
    var nav = box.querySelector(".pj-nav");
    var prev = box.querySelector("[data-prev]");
    var next = box.querySelector("[data-next]");
    if (!track || !nav) return;
    function update() {
      var max = track.scrollWidth - track.clientWidth;
      nav.hidden = max <= 2;
      prev.disabled = track.scrollLeft <= 2;
      next.disabled = track.scrollLeft >= max - 2;
    }
    function go(dir) {
      track.scrollBy({ left: dir * track.clientWidth, behavior: "smooth" });
    }
    prev.addEventListener("click", function () { go(-1); });
    next.addEventListener("click", function () { go(1); });
    track.addEventListener("scroll", function () { window.requestAnimationFrame(update); }, { passive: true });
    window.addEventListener("resize", update);
    update();
  });
})();
