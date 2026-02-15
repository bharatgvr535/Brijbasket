/* ===============================
   DIWALI SPARK / DIYA EFFECT
   (Theme-only JS)
================================ */

function createSpark(count) {
    const container = document.querySelector("#heroSection");
    if (!container) return;

    for (let i = 0; i < count; i++) {
        const spark = document.createElement("div");
        spark.className = "diwali-spark";

        spark.style.left = Math.random() * 100 + "%";
        spark.style.animationDuration = (6 + Math.random() * 6) + "s";
        spark.style.animationDelay = Math.random() * 5 + "s";

        container.appendChild(spark);
    }
}

/* Spark styles injected once */
(function injectSparkCSS() {
    if (document.getElementById("diwali-spark-style")) return;

    const style = document.createElement("style");
    style.id = "diwali-spark-style";
    style.innerHTML = `
        .diwali-spark {
            position: absolute;
            bottom: -10px;
            width: 6px;
            height: 6px;
            background: radial-gradient(circle, #fff7ed, #f97316);
            border-radius: 50%;
            opacity: 0.8;
            pointer-events: none;
            animation: diwaliSparkFloat linear infinite;
        }

        @keyframes diwaliSparkFloat {
            from {
                transform: translateY(0) scale(1);
                opacity: 0.9;
            }
            to {
                transform: translateY(-120vh) scale(0.4);
                opacity: 0;
            }
        }
    `;
    document.head.appendChild(style);
})();

/* 🔥 Execute immediately */
createSpark(25);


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
