(function () {
  "use strict";

  // Theme toggle
  var savedTheme = null;
  try { savedTheme = localStorage.getItem("ta-theme"); } catch (e) {}
  if (savedTheme === "dark") document.documentElement.setAttribute("data-theme", "dark");
  var themeBtn = document.getElementById("theme-btn");
  if (themeBtn) {
    function syncThemeIcon() {
      themeBtn.textContent = document.documentElement.getAttribute("data-theme") === "dark" ? "☀" : "☾";
      themeBtn.title = document.documentElement.getAttribute("data-theme") === "dark" ? "切换浅色模式" : "切换深色模式";
    }
    syncThemeIcon();
    themeBtn.addEventListener("click", function () {
      var dark = document.documentElement.getAttribute("data-theme") === "dark";
      if (dark) document.documentElement.removeAttribute("data-theme");
      else document.documentElement.setAttribute("data-theme", "dark");
      try { localStorage.setItem("ta-theme", dark ? "light" : "dark"); } catch (e) {}
      syncThemeIcon();
    });
  }

  // Copy code buttons
  document.addEventListener("click", function (e) {
    var btn = e.target.closest(".copy-btn");
    if (btn) {
      var block = btn.closest(".code-block");
      var code = block && block.querySelector("pre");
      if (code) {
        navigator.clipboard.writeText(code.innerText).then(function () {
          var old = btn.textContent;
          btn.textContent = "已复制 ✓";
          setTimeout(function () { btn.textContent = old; }, 1600);
        });
      }
      return;
    }
    var img = e.target.closest(".shot img");
    if (img) {
      var lb = document.getElementById("lightbox");
      if (lb) {
        lb.querySelector("img").src = img.src;
        lb.classList.add("open");
      }
    }
  });

  var lb = document.getElementById("lightbox");
  if (lb) {
    lb.addEventListener("click", function () { lb.classList.remove("open"); });
  }
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && lb) lb.classList.remove("open");
  });

  // Model index filtering
  var dataEl = document.getElementById("model-data");
  var grid = document.getElementById("model-grid");
  if (!dataEl || !grid) return;

  var models = JSON.parse(dataEl.textContent);
  var search = document.getElementById("f-search");
  var vendor = document.getElementById("f-vendor");
  var type = document.getElementById("f-type");
  var sort = document.getElementById("f-sort");
  var count = document.getElementById("f-count");

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function render() {
    var q = (search.value || "").trim().toLowerCase();
    var v = vendor.value;
    var t = type.value;
    var list = models.filter(function (m) {
      if (v && m.vendor !== v) return false;
      if (t && m.type !== t) return false;
      if (q) {
        var hay = (m.name + " " + m.vendor + " " + m.desc + " " + m.tags + " " + m.type +
          (m.dom ? " 国产 官方折 官方折扣 便宜 实惠 稳定" : " 国外 免翻墙 免魔法 国内直连")).toLowerCase();
        if (hay.indexOf(q) === -1) return false;
      }
      return true;
    });

    list.sort(function (a, b) {
      if (sort.value === "name") return a.name.localeCompare(b.name);
      if (sort.value === "price") return (a.price || 0) - (b.price || 0);
      return (b.created || 0) - (a.created || 0);
    });

    count.textContent = "显示 " + list.length + " / " + models.length + " 个模型";
    if (!list.length) {
      grid.innerHTML = '<div class="note">没有匹配的模型，换个关键词试试。</div>';
      return;
    }
    grid.innerHTML = list.map(function (m) {
      var priceStr = m.price ? "$" + m.price + " / " + m.unit : "按量计费";
      var regionBadge = '<span class="badge ' + (m.dom ? 'gold' : 'blue') + '">' +
        esc(m.badge || (m.dom ? '官方价约 1.5 折' : '免魔法 · 免翻墙')) + '</span>';
      return '<a class="mcard' + (m.hot ? " hot" : "") + '" href="models/' + encodeURIComponent(m.file) + '">' +
        '<div class="top"><span class="name">' + esc(m.name) + '</span>' +
        '<span class="mbadges">' + (m.hot ? '<span class="badge purple">重点</span>' : '') + regionBadge + '</span></div>' +
        '<div class="vendor">' + esc(m.vendor) + ' · ' + esc(m.type) + '</div>' +
        '<div class="desc">' + esc(m.desc || "详见模型介绍文章") + '</div>' +
        '<div class="meta"><span>' + esc(priceStr) + '</span><span>' + esc(m.groups) + ' 个分组</span>' +
        (m.tags ? '<span>' + esc(m.tags.split(",").slice(0, 3).join(" · ")) + '</span>' : '') + '</div>' +
        '</a>';
    }).join("");
  }

  [search, vendor, type, sort].forEach(function (el) {
    if (el) el.addEventListener("input", render);
    if (el) el.addEventListener("change", render);
  });
  render();
})();
