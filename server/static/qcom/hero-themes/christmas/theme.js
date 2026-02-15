/* ===============================
   CHRISTMAS SNOWFALL THEME
================================ */

function createSnow(layerClass, count, speedRange, sizeRange) {
    const layer = document.querySelector(layerClass);
    if (!layer) return;

    /* 🔑 enable layer */
    layer.style.display = "block";
    layer.innerHTML = "";

    for (let i = 0; i < count; i++) {
        const flake = document.createElement("div");
        flake.className = "snowflake";

        const size = Math.random() * sizeRange + 2;
        const duration = Math.random() * speedRange + speedRange;
        const drift = (Math.random() * 40 - 20) + "px";

        flake.style.left = Math.random() * 100 + "%";
        flake.style.width = size + "px";
        flake.style.height = size + "px";
        flake.style.animationDuration = duration + "s";
        flake.style.animationDelay = Math.random() * duration + "s";
        flake.style.setProperty("--drift", drift);

        layer.appendChild(flake);
    }
}

/* 🔥 EXECUTE IMMEDIATELY (NOT DOMContentLoaded) */
createSnow(".layer-back", 25, 20, 4);
createSnow(".layer-mid",  35, 15, 6);
createSnow(".layer-front",45, 10, 8);


/* ===============================
   CHRISTMAS CTA : SECRET SANTA
================================ */

(function renderSecretSantaCTA() {
    const mount = document.getElementById("heroThemeCTA");
    if (!mount) return;

    mount.innerHTML = `
        <div class="secret-santa">
            <div>
                <strong>Let’s play Secret Santa</strong>
                <span>Get ready for the Christmas cheer!</span>
            </div>
            <button>Play</button>
        </div>
    `;
})();


(function () {
    if (window.__diwali_loaded) return;
    window.__diwali_loaded = true;

    const hero = document.getElementById("heroSection");
    if (!hero) return;

    for (let i = 0; i < 25; i++) {
        const spark = document.createElement("div");
        spark.className = "diwali-spark";
        spark.style.left = Math.random() * 100 + "%";
        spark.style.animationDuration = (6 + Math.random() * 6) + "s";
        hero.appendChild(spark);
    }
})();