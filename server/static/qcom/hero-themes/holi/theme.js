/* ===============================
   HOLI COLORFUL FESTIVAL THEME
   WITH ENHANCED SPRINKLES
================================ */

// Expanded Holi colors palette
const holiColors = [
    "#FF4081", "#3F51B5", "#4CAF50", "#FFC107", 
    "#E91E63", "#9C27B0", "#00BCD4", "#FF5722",
    "#8BC34A", "#FF9800", "#795548", "#607D8B",
    "#CDDC39", "#009688", "#673AB7"
];

function createHoliFloaters(layerClass, count, sizeRange) {
    const layer = document.querySelector(layerClass);
    if (!layer) return;

    layer.style.display = "block";
    layer.innerHTML = "";

    for (let i = 0; i < count; i++) {
        const floater = document.createElement("div");
        floater.className = "holi-floater";

        const size = Math.random() * sizeRange + 8;
        const duration = Math.random() * 10 + 15;
        const color = holiColors[Math.floor(Math.random() * holiColors.length)];
        const delay = Math.random() * 5;

        floater.style.left = Math.random() * 100 + "%";
        floater.style.width = size + "px";
        floater.style.height = size + "px";
        floater.style.animationDuration = duration + "s";
        floater.style.animationDelay = delay + "s";
        floater.style.backgroundColor = color;
        floater.style.boxShadow = `0 0 ${size/2}px ${color}`;

        layer.appendChild(floater);
    }
}

function createHoliSprinkles(containerClass, count) {
    const container = document.querySelector(containerClass);
    if (!container) return;

    for (let i = 0; i < count; i++) {
        const sprinkle = document.createElement("div");
        sprinkle.className = "holi-sprinkle";

        const size = Math.random() * 6 + 2;
        const duration = Math.random() * 5 + 4;
        const color = holiColors[Math.floor(Math.random() * holiColors.length)];
        const delay = Math.random() * 3;
        const left = Math.random() * 100;

        sprinkle.style.left = left + "%";
        sprinkle.style.width = size + "px";
        sprinkle.style.height = size + "px";
        sprinkle.style.animationDuration = duration + "s";
        sprinkle.style.animationDelay = delay + "s";
        sprinkle.style.backgroundColor = color;

        container.appendChild(sprinkle);
    }
}

function createHoliConfetti(containerClass, count) {
    const container = document.querySelector(containerClass);
    if (!container) return;

    for (let i = 0; i < count; i++) {
        const confetti = document.createElement("div");
        confetti.className = "holi-confetti";

        // Random shape: 0=square, 1=triangle, 2=diamond
        const shape = Math.floor(Math.random() * 3);
        const size = Math.random() * 12 + 4;
        const duration = Math.random() * 8 + 8;
        const color = holiColors[Math.floor(Math.random() * holiColors.length)];
        const delay = Math.random() * 5;
        const left = Math.random() * 100;

        confetti.style.left = left + "%";
        confetti.style.width = size + "px";
        confetti.style.height = size + "px";
        confetti.style.animationDuration = duration + "s";
        confetti.style.animationDelay = delay + "s";
        confetti.style.backgroundColor = color;

        if (shape === 0) {
            // Square
            confetti.style.borderRadius = "2px";
        } else if (shape === 1) {
            // Triangle
            confetti.style.width = "0";
            confetti.style.height = "0";
            confetti.style.borderLeft = size/2 + "px solid transparent";
            confetti.style.borderRight = size/2 + "px solid transparent";
            confetti.style.borderBottom = size + "px solid " + color;
            confetti.style.backgroundColor = "transparent";
        } else {
            // Diamond
            confetti.style.transform = "rotate(45deg)";
        }

        container.appendChild(confetti);
    }
}

function createHoliSparkles(containerClass, count) {
    const container = document.querySelector(containerClass);
    if (!container) return;

    for (let i = 0; i < count; i++) {
        const sparkle = document.createElement("div");
        sparkle.className = "holi-sparkle";

        const color = holiColors[Math.floor(Math.random() * holiColors.length)];
        const delay = Math.random() * 2;
        const left = Math.random() * 100;
        const top = Math.random() * 100;

        sparkle.style.left = left + "%";
        sparkle.style.top = top + "%";
        sparkle.style.animationDelay = delay + "s";
        sparkle.style.backgroundColor = color;
        sparkle.style.boxShadow = `0 0 4px ${color}`;

        container.appendChild(sparkle);
    }
}

function createHoliSwirls(containerClass, count) {
    const container = document.querySelector(containerClass);
    if (!container) return;

    for (let i = 0; i < count; i++) {
        const swirl = document.createElement("div");
        swirl.className = "holi-swirl";

        const size = Math.random() * 300 + 100;
        const duration = Math.random() * 15 + 15;
        const color = holiColors[Math.floor(Math.random() * holiColors.length)];
        const delay = Math.random() * 5;
        const left = Math.random() * 100;
        const top = Math.random() * 100;

        swirl.style.left = left + "%";
        swirl.style.top = top + "%";
        swirl.style.width = size + "px";
        swirl.style.height = size + "px";
        swirl.style.animationDuration = duration + "s";
        swirl.style.animationDelay = delay + "s";
        swirl.style.backgroundColor = color;

        container.appendChild(swirl);
    }
}

function createColorSplashes(containerClass, count) {
    const container = document.querySelector(containerClass);
    if (!container) return;

    for (let i = 0; i < count; i++) {
        const splash = document.createElement("div");
        splash.className = "color-splash";

        const size = Math.random() * 200 + 80;
        const duration = Math.random() * 8 + 6;
        const color = holiColors[Math.floor(Math.random() * holiColors.length)];
        const delay = Math.random() * 3;
        const left = Math.random() * 100;
        const top = Math.random() * 100;

        splash.style.width = size + "px";
        splash.style.height = size + "px";
        splash.style.animationDuration = duration + "s";
        splash.style.animationDelay = delay + "s";
        splash.style.backgroundColor = color;
        splash.style.left = left + "%";
        splash.style.top = top + "%";

        container.appendChild(splash);
    }
}

/* 🔥 EXECUTE ALL EFFECTS IMMEDIATELY */
createHoliFloaters(".holi-back-layer", 30, 15);
createHoliFloaters(".holi-mid-layer", 40, 20);
createHoliFloaters(".holi-front-layer", 50, 25);
createHoliSprinkles(".hero-banner", 80);
createHoliConfetti(".hero-banner", 60);
createHoliSparkles(".hero-banner", 100);
createHoliSwirls(".hero-banner", 5);
createColorSplashes(".hero-banner", 10);

// Auto-generate more sprinkles every 20 seconds
setInterval(() => {
    createHoliSprinkles(".hero-banner", 20);
    createHoliConfetti(".hero-banner", 15);
}, 20000);

/* ===============================
   HOLI FESTIVAL CTA
================================ */

(function renderHoliFestivalCTA() {
    const mount = document.getElementById("heroThemeCTA");
    if (!mount) return;

    mount.innerHTML = `
        <div class="holi-festival-cta">
            <div>
                <strong>🎉 Celebrate Holi with Us!</strong>
                <span>Get 40% off on colors, sweets & party supplies</span>
            </div>
            <button>Shop Holi Specials</button>
        </div>
    `;
    
    const holiButton = mount.querySelector('button');
    if (holiButton) {
        holiButton.addEventListener('click', function() {
            createHoliClickEffect(this);
            createParticleBurst(this);
            console.log('Holi festival CTA clicked!');
            // window.location.href = '/holi-offers';
        });
    }
})();

/* ===============================
   ENHANCED HOLI COLOR BURST EFFECT
================================ */

function createHoliClickEffect(element) {
    const rect = element.getBoundingClientRect();
    const x = rect.left + rect.width / 2;
    const y = rect.top + rect.height / 2;
    
    for (let i = 0; i < 25; i++) {
        const particle = document.createElement('div');
        particle.className = 'burst-particle';
        
        const size = Math.random() * 15 + 5;
        const color = holiColors[Math.floor(Math.random() * holiColors.length)];
        const angle = Math.random() * Math.PI * 2;
        const distance = 50 + Math.random() * 100;
        const tx = Math.cos(angle) * distance;
        const ty = Math.sin(angle) * distance;
        
        particle.style.position = 'fixed';
        particle.style.width = size + 'px';
        particle.style.height = size + 'px';
        particle.style.borderRadius = '50%';
        particle.style.backgroundColor = color;
        particle.style.left = x + 'px';
        particle.style.top = y + 'px';
        particle.style.pointerEvents = 'none';
        particle.style.zIndex = '9999';
        particle.style.setProperty('--tx', tx + 'px');
        particle.style.setProperty('--ty', ty + 'px');
        particle.style.boxShadow = `0 0 ${size/2}px ${color}`;
        
        document.body.appendChild(particle);
        
        setTimeout(() => {
            document.body.removeChild(particle);
        }, 1500);
    }
}

/* NEW: Particle burst effect */
function createParticleBurst(element) {
    const burst = document.createElement('div');
    burst.className = 'particle-burst';
    
    const rect = element.getBoundingClientRect();
    burst.style.left = rect.left + rect.width/2 + 'px';
    burst.style.top = rect.top + rect.height/2 + 'px';
    
    document.body.appendChild(burst);
    
    // Create particles for the burst
    for (let i = 0; i < 15; i++) {
        const particle = document.createElement('div');
        particle.className = 'burst-particle';
        
        const size = Math.random() * 8 + 3;
        const color = holiColors[Math.floor(Math.random() * holiColors.length)];
        const angle = Math.random() * Math.PI * 2;
        const distance = 30 + Math.random() * 60;
        const tx = Math.cos(angle) * distance;
        const ty = Math.sin(angle) * distance;
        
        particle.style.width = size + 'px';
        particle.style.height = size + 'px';
        particle.style.backgroundColor = color;
        particle.style.setProperty('--tx', tx + 'px');
        particle.style.setProperty('--ty', ty + 'px');
        particle.style.borderRadius = Math.random() > 0.5 ? '50%' : '2px';
        
        burst.appendChild(particle);
    }
    
    setTimeout(() => {
        document.body.removeChild(burst);
    }, 1500);
}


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