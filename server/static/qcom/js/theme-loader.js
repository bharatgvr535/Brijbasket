// ===============================
// GLOBAL FESTIVAL THEME LOADER
// ===============================
(function () {
    let appliedTheme = null;

    function applyHeroTheme(theme) {
        if (!theme || theme === appliedTheme) return;

        appliedTheme = theme;

        // Remove old theme CSS
        document
            .querySelectorAll("link[data-hero-theme]")
            .forEach(el => el.remove());

        // Remove old theme JS
        document
            .querySelectorAll("script[data-hero-theme]")
            .forEach(el => el.remove());

        // Load theme CSS
        const css = document.createElement("link");
        css.rel = "stylesheet";
        css.href = `/static/qcom/hero-themes/${theme}/theme.css`;
        css.dataset.heroTheme = theme;
        document.head.appendChild(css);

        // Load theme JS
        const js = document.createElement("script");
        js.src = `/static/qcom/hero-themes/${theme}/theme.js`;
        js.defer = true;
        js.dataset.heroTheme = theme;
        document.body.appendChild(js);
    }

    // Fetch active theme once
    function loadActiveTheme() {
        fetch("/qcom/api/hero-theme")
            .then(res => res.json())
            .then(data => {
                if (data?.theme) {
                    applyHeroTheme(data.theme);
                }
            })
            .catch(err => {
                console.warn("Theme load failed:", err);
            });
    }

    // Run after DOM is ready
    document.addEventListener("DOMContentLoaded", loadActiveTheme);
})();
