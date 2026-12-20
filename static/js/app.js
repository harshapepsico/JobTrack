lucide.createIcons();

(function () {
  const toggles = Array.from(document.querySelectorAll("[data-menu-toggle]"));
  if (!toggles.length) return;

  function menuFor(toggle) {
    return document.getElementById(toggle.getAttribute("aria-controls"));
  }

  function setOpen(toggle, open) {
    const menu = menuFor(toggle);
    if (!menu) return;
    menu.hidden = !open;
    if (open && toggle.hasAttribute("data-menu-floating")) {
      // Fixed positioning keeps the menu from being clipped by the scrolling table wrapper.
      const rect = toggle.getBoundingClientRect();
      menu.style.top = rect.bottom + 4 + "px";
      menu.style.left = Math.max(8, rect.right - menu.offsetWidth) + "px";
    }
    toggle.setAttribute("aria-expanded", String(open));
  }

  function openToggles() {
    return toggles.filter(function (t) {
      const menu = menuFor(t);
      return menu && !menu.hidden;
    });
  }

  toggles.forEach(function (toggle) {
    toggle.addEventListener("click", function (e) {
      // Stop the document handler below from immediately closing the menu we just toggled.
      e.stopPropagation();
      const willOpen = menuFor(toggle).hidden;
      openToggles().forEach(function (t) { setOpen(t, false); });
      setOpen(toggle, willOpen);
    });
  });

  document.addEventListener("click", function (e) {
    openToggles().forEach(function (t) {
      if (!menuFor(t).contains(e.target)) setOpen(t, false);
    });
  });

  function closeFloating() {
    openToggles().forEach(function (t) {
      if (t.hasAttribute("data-menu-floating")) setOpen(t, false);
    });
  }
  window.addEventListener("scroll", closeFloating, true);
  window.addEventListener("resize", closeFloating);

  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    openToggles().forEach(function (t) {
      setOpen(t, false);
      t.focus();
    });
  });
})();
