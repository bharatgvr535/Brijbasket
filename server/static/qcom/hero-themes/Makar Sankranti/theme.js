/* ===============================
   LOHRI & MAKAR SANKRANTI FESTIVAL THEME
   Combining bonfire warmth with kite festival
================================ */

// Lohri colors - warm fire tones
const lohriColors = [
    "#FF6B35", "#FF8C42", "#FFD166", "#E63946",
    "#F4A261", "#E76F51", "#FF9F1C", "#FF5400"
];

// Traditional treats for Lohri
const treatTypes = ['popcorn', 'sesame', 'jaggery', 'peanut'];

function createBonfire() {
    const container = document.querySelector(".hero-banner");
    if (!container) return;
    
    // Create bonfire container
    const bonfireDiv = document.createElement("div");
    bonfireDiv.className = "bonfire-container";
    
    // Add wood logs
    for (let i = 1; i <= 3; i++) {
        const wood = document.createElement("div");
        wood.className = `wood-log`;
        bonfireDiv.appendChild(wood);
    }
    
    // Add flames
    const flameLarge = document.createElement("div");
    flameLarge.className = "fire-flame flame-large";
    bonfireDiv.appendChild(flameLarge);
    
    const flameMedium = document.createElement("div");
    flameMedium.className = "fire-flame flame-medium";
    bonfireDiv.appendChild(flameMedium);
    
    const flameSmall = document.createElement("div");
    flameSmall.className = "fire-flame flame-small";
    bonfireDiv.appendChild(flameSmall);
    
    // Add fire glow
    const glow = document.createElement("div");
    glow.className = "fire-glow";
    bonfireDiv.appendChild(glow);
    
    container.appendChild(bonfireDiv);
}

function createSparks(count) {
    const container = document.querySelector(".hero-banner");
    if (!container) return;
    
    for (let i = 0; i < count; i++) {
        const spark = document.createElement("div");
        spark.className = "spark";
        
        const left = 50 + (Math.random() * 20 - 10); // Around bonfire
        const delay = Math.random() * 2;
        const duration = Math.random() * 2 + 1;
        const sparkX = (Math.random() * 40 - 20) + "px";
        
        spark.style.left = left + "%";
        spark.style.bottom = "120px";
        spark.style.animationDelay = delay + "s";
        spark.style.animationDuration = duration + "s";
        spark.style.setProperty("--spark-x", sparkX);
        spark.style.backgroundColor = lohriColors[Math.floor(Math.random() * 3)]; // Use fire colors
        
        container.appendChild(spark);
    }
}

function createLohriTreats(count) {
    const container = document.querySelector(".hero-banner");
    if (!container) return;
    
    for (let i = 0; i < count; i++) {
        const treat = document.createElement("div");
        treat.className = "lohri-treat";
        
        const treatType = treatTypes[Math.floor(Math.random() * treatTypes.length)];
        const size = treatType === 'sesame' ? 3 : 
                     treatType === 'popcorn' ? 8 : 
                     treatType === 'peanut' ? 6 : 10;
        
        const left = Math.random() * 100;
        const delay = Math.random() * 5;
        const duration = Math.random() * 10 + 8;
        const color = treatType === 'sesame' ? "#8B4513" :
                     treatType === 'jaggery' ? "#D2691E" :
                     treatType === 'peanut' ? "#A0522D" : "#F5DEB3";
        
        // Make popcorn irregular shaped
        if (treatType === 'popcorn') {
            treat.style.borderRadius = "50% 30% 70% 40% / 40% 60% 30% 70%";
        } else if (treatType === 'peanut') {
            treat.style.borderRadius = "40%";
        }
        
        treat.style.left = left + "%";
        treat.style.width = size + "px";
        treat.style.height = size + "px";
        treat.style.animationDelay = delay + "s";
        treat.style.animationDuration = duration + "s";
        treat.style.backgroundColor = color;
        
        container.appendChild(treat);
    }
}

function createNightKites(count) {
    const container = document.querySelector(".hero-banner");
    if (!container) return;
    
    for (let i = 0; i < count; i++) {
        const kiteContainer = document.createElement("div");
        kiteContainer.className = "sankranti-kite";
        
        const kite = document.createElement("div");
        kite.className = "kite-night";
        kite.style.filter = `hue-rotate(${Math.random() * 90}deg)`;
        
        const delay = Math.random() * 10;
        const duration = Math.random() * 20 + 20;
        const left = Math.random() * 100;
        
        kiteContainer.style.left = left + "%";
        kiteContainer.style.animationDelay = delay + "s";
        kiteContainer.style.animationDuration = duration + "s";
        
        // Add kite string
        const string = document.createElement("div");
        string.className = "kite-string-glow";
        string.style.left = "50%";
        string.style.transform = `rotate(${Math.random() * 30 - 15}deg)`;
        
        kiteContainer.appendChild(kite);
        kiteContainer.appendChild(string);
        container.appendChild(kiteContainer);
    }
}

function createLanterns(count) {
    const container = document.querySelector(".hero-banner");
    if (!container) return;
    
    for (let i = 0; i < count; i++) {
        const lantern = document.createElement("div");
        lantern.className = "lantern";
        
        const left = Math.random() * 90 + 5;
        const top = Math.random() * 60 + 10;
        const delay = Math.random() * 3;
        const duration = Math.random() * 4 + 2;
        
        lantern.style.left = left + "%";
        lantern.style.top = top + "%";
        lantern.style.animationDelay = delay + "s";
        lantern.style.animationDuration = duration + "s";
        lantern.style.backgroundColor = lohriColors[Math.floor(Math.random() * lohriColors.length)];
        
        container.appendChild(lantern);
    }
}

function createWheatStalks(count) {
    const container = document.querySelector(".hero-banner");
    if (!container) return;
    
    for (let i = 0; i < count; i++) {
        const wheat = document.createElement("div");
        wheat.className = "wheat-stalk";
        
        const left = Math.random() * 100;
        const height = Math.random() * 30 + 20;
        
        wheat.style.left = left + "%";
        wheat.style.height = height + "px";
        
        container.appendChild(wheat);
    }
}

function createDrumBeats() {
    const container = document.querySelector(".hero-banner");
    if (!container) return;
    
    // Create periodic drum beats
    setInterval(() => {
        const beat = document.createElement("div");
        beat.className = "drum-beat";
        
        const left = Math.random() * 100;
        const top = Math.random() * 100;
        
        beat.style.left = left + "%";
        beat.style.top = top + "%";
        
        container.appendChild(beat);
        
        // Remove after animation
        setTimeout(() => {
            if (beat.parentNode) {
                beat.parentNode.removeChild(beat);
            }
        }, 2000);
    }, 3000);
}

/* ?? EXECUTE ALL EFFECTS IMMEDIATELY */
createBonfire();
createSparks(20);
createLohriTreats(25);
createNightKites(8);
createLanterns(6);
createWheatStalks(10);
createDrumBeats();

// Periodically add more sparks
setInterval(() => {
    createSparks(5);
}, 3000);

// Periodically add more treats
setInterval(() => {
    createLohriTreats(3);
}, 5000);

/* ===============================
   LOHRI & SANKRANTI CTA
================================ */

(function renderLohriCTA() {
    const mount = document.getElementById("heroThemeCTA");
    if (!mount) return;

    mount.innerHTML = `
        <div class="lohri-cta">
            <div>
                <strong>🔥 Celebrate Lohri & Sankranti!</strong>
                <span>Get bonfire kits, kites & traditional sweets upto 40% off</span>
            </div>
            <button class="lohri-cta-btn">Warm Deals</button>
        </div>
    `;

    const lohriButton = mount.querySelector(".lohri-cta-btn");

    if (lohriButton) {
        lohriButton.addEventListener("click", function () {
            // Optional visual effect
            if (typeof createFireworkEffect === "function") {
                createFireworkEffect(this);
            }

            // Small delay so animation is visible
            setTimeout(() => {
                window.location.href = "/qcom/offers";
            }, 250);
        });
    }
})();


/* ===============================
   FIREWORK EFFECT ON BUTTON CLICK
================================ */

function createFireworkEffect(element) {
    const rect = element.getBoundingClientRect();
    const x = rect.left + rect.width / 2;
    const y = rect.top + rect.height / 2;
    
    // Create firework burst
    const burstCount = 16;
    
    for (let i = 0; i < burstCount; i++) {
        const particle = document.createElement("div");
        particle.className = "spark";
        particle.style.position = "fixed";
        particle.style.left = x + "px";
        particle.style.top = y + "px";
        particle.style.width = "6px";
        particle.style.height = "6px";
        particle.style.zIndex = "9999";
        particle.style.backgroundColor = lohriColors[Math.floor(Math.random() * lohriColors.length)];
        particle.style.borderRadius = "50%";
        
        const angle = (i * 360 / burstCount) * Math.PI / 180;
        const distance = 50;
        const tx = Math.cos(angle) * distance + "px";
        const ty = Math.sin(angle) * distance + "px";
        const duration = Math.random() * 0.5 + 0.5;
        
        particle.style.setProperty("--spark-x", tx);
        particle.style.animation = `sparkFly ${duration}s ease-out forwards`;
        particle.style.animationDelay = "0s";
        
        document.body.appendChild(particle);
        
        // Remove after animation
        setTimeout(() => {
            if (particle.parentNode) {
                particle.parentNode.removeChild(particle);
            }
        }, duration * 1000);
    }
    
    // Create a popcorn/treat shower
    setTimeout(() => {
        for (let i = 0; i < 10; i++) {
            const treat = document.createElement("div");
            treat.className = "lohri-treat";
            treat.style.position = "fixed";
            treat.style.left = x + "px";
            treat.style.top = y + "px";
            treat.style.width = "8px";
            treat.style.height = "8px";
            treat.style.zIndex = "9998";
            treat.style.backgroundColor = ["#D2691E", "#A0522D", "#F5DEB3"][Math.floor(Math.random() * 3)];
            treat.style.animation = `treatFly ${Math.random() * 2 + 1}s ease-out forwards`;
            
            document.body.appendChild(treat);
            
            setTimeout(() => {
                if (treat.parentNode) {
                    treat.parentNode.removeChild(treat);
                }
            }, 3000);
        }
    }, 300);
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