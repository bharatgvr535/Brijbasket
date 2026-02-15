/* ===============================
   REPUBLIC DAY & INDEPENDENCE DAY
   Patriotic Tricolor Theme
================================ */

// Indian flag colors
const flagColors = {
    saffron: "#FF9933",
    white: "#FFFFFF",
    green: "#138808",
    blue: "#000080",
    gold: "#FFD700"
};

function createAshokaChakra() {
    const container = document.querySelector(".hero-banner");
    if (!container) return;
    
    const chakra = document.createElement("div");
    chakra.className = "ashoka-chakra";
    
    // Create outer circle
    const circle = document.createElement("div");
    circle.className = "chakra-circle";
    
    // Create 24 spokes
    const spokes = document.createElement("div");
    spokes.className = "chakra-spokes";
    
    for (let i = 0; i < 24; i++) {
        const spoke = document.createElement("div");
        spoke.className = "spoke";
        spokes.appendChild(spoke);
    }
    
    // Add small circle in center
    const center = document.createElement("div");
    center.style.position = "absolute";
    center.style.width = "20px";
    center.style.height = "20px";
    center.style.background = flagColors.blue;
    center.style.borderRadius = "50%";
    center.style.left = "50%";
    center.style.top = "50%";
    center.style.transform = "translate(-50%, -50%)";
    center.style.zIndex = "2";
    
    chakra.appendChild(circle);
    chakra.appendChild(spokes);
    chakra.appendChild(center);
    
    container.appendChild(chakra);
}

function createFlyingFlags(count) {
    const container = document.querySelector(".hero-banner");
    if (!container) return;
    
    for (let i = 0; i < count; i++) {
        const flag = document.createElement("div");
        flag.className = "flying-flag";
        
        // Randomize properties
        const delay = Math.random() * 10;
        const duration = Math.random() * 15 + 20;
        const size = Math.random() * 0.5 + 0.8;
        const rotate = Math.random() * 20 - 10;
        
        // Create flag stripes
        const stripes = document.createElement("div");
        stripes.className = "flag-stripes";
        
        const saffron = document.createElement("div");
        saffron.className = "flag-stripe stripe-saffron";
        
        const white = document.createElement("div");
        white.className = "flag-stripe stripe-white";
        
        const green = document.createElement("div");
        green.className = "flag-stripe stripe-green";
        
        stripes.appendChild(saffron);
        stripes.appendChild(white);
        stripes.appendChild(green);
        
        // Add mini chakra on white stripe
        const miniChakra = document.createElement("div");
        miniChakra.className = "mini-chakra";
        
        white.appendChild(miniChakra);
        
        // Add flag pole
        const pole = document.createElement("div");
        pole.className = "flag-pole";
        
        // Add to flag
        flag.appendChild(pole);
        flag.appendChild(stripes);
        
        // Apply styling
        flag.style.left = Math.random() * 100 + "%";
        flag.style.animationDelay = delay + "s";
        flag.style.animationDuration = duration + "s";
        flag.style.transform = `scale(${size}) rotate(${rotate}deg)`;
        
        container.appendChild(flag);
    }
}

function createSparkles(count) {
    const container = document.querySelector(".hero-banner");
    if (!container) return;
    
    for (let i = 0; i < count; i++) {
        const sparkle = document.createElement("div");
        sparkle.className = "india-sparkle";
        
        const left = Math.random() * 100;
        const top = Math.random() * 100;
        const delay = Math.random() * 2;
        const color = Math.random() > 0.5 ? flagColors.gold : flagColors.blue;
        const size = Math.random() * 4 + 2;
        
        sparkle.style.left = left + "%";
        sparkle.style.top = top + "%";
        sparkle.style.animationDelay = delay + "s";
        sparkle.style.width = size + "px";
        sparkle.style.height = size + "px";
        sparkle.style.backgroundColor = color;
        
        container.appendChild(sparkle);
    }
}

function createCelebrationLights(count) {
    const container = document.querySelector(".hero-banner");
    if (!container) return;
    
    for (let i = 0; i < count; i++) {
        const light = document.createElement("div");
        light.className = "celebration-light";
        
        const left = Math.random() * 100;
        const delay = Math.random() * 5;
        const duration = Math.random() * 8 + 6;
        const colors = [flagColors.saffron, flagColors.white, flagColors.green, flagColors.gold];
        const color = colors[Math.floor(Math.random() * colors.length)];
        const size = Math.random() * 6 + 3;
        
        light.style.left = left + "%";
        light.style.animationDelay = delay + "s";
        light.style.animationDuration = duration + "s";
        light.style.width = size + "px";
        light.style.height = size + "px";
        light.style.backgroundColor = color;
        
        container.appendChild(light);
    }
}

function createFlagPole() {
    const container = document.querySelector(".hero-banner");
    if (!container) return;
    
    const poleContainer = document.createElement("div");
    poleContainer.className = "flag-pole-container";
    
    const pole = document.createElement("div");
    pole.className = "main-flag-pole";
    
    const flag = document.createElement("div");
    flag.className = "main-flag";
    
    // Add mini chakra to main flag
    const mainChakra = document.createElement("div");
    mainChakra.style.position = "absolute";
    mainChakra.style.width = "12px";
    mainChakra.style.height = "12px";
    mainChakra.style.border = "1px solid " + flagColors.blue;
    mainChakra.style.borderRadius = "50%";
    mainChakra.style.background = flagColors.white;
    mainChakra.style.left = "33.33%";
    mainChakra.style.top = "50%";
    mainChakra.style.transform = "translate(-50%, -50%)";
    mainChakra.style.zIndex = "1";
    
    flag.appendChild(mainChakra);
    
    poleContainer.appendChild(pole);
    poleContainer.appendChild(flag);
    container.appendChild(poleContainer);
}

function createPatrioticGlow() {
    const container = document.querySelector(".hero-banner");
    if (!container) return;
    
    const glow = document.createElement("div");
    glow.className = "patriotic-glow";
    container.appendChild(glow);
}

// Create text particles that form "INDIA" or "26 JAN" or "15 AUG"
function createTextParticles(text) {
    const container = document.querySelector(".hero-banner");
    if (!container) return;
    
    const particleContainer = document.createElement("div");
    particleContainer.style.position = "absolute";
    particleContainer.style.top = "20%";
    particleContainer.style.left = "10%";
    particleContainer.style.zIndex = "2";
    
    for (let i = 0; i < text.length; i++) {
        const char = document.createElement("div");
        char.style.position = "absolute";
        char.style.left = (i * 30) + "px";
        char.style.fontSize = "24px";
        char.style.fontWeight = "bold";
        char.style.color = [flagColors.saffron, flagColors.green, flagColors.blue][i % 3];
        char.style.textShadow = "0 2px 4px rgba(0,0,0,0.3)";
        char.style.opacity = "0.7";
        char.style.animation = `textFloat 4s ease-in-out infinite ${i * 0.2}s`;
        char.textContent = text[i];
        
        // Add animation
        const style = document.createElement('style');
        style.textContent = `
            @keyframes textFloat {
                0%, 100% { transform: translateY(0) rotate(0deg); }
                50% { transform: translateY(-10px) rotate(5deg); }
            }
        `;
        document.head.appendChild(style);
        
        particleContainer.appendChild(char);
    }
    
    container.appendChild(particleContainer);
}

/* ?? EXECUTE ALL EFFECTS IMMEDIATELY */
createAshokaChakra();
createFlyingFlags(12);
createSparkles(50);
createCelebrationLights(25);
createFlagPole();
createPatrioticGlow();
createTextParticles("JAI HIND");

// Create flowing flag background
function createFlagBackground() {
    const container = document.querySelector(".hero-banner");
    if (!container) return;
    
    const flagBG = document.createElement("div");
    flagBG.className = "flag-background";
    container.appendChild(flagBG);
}

createFlagBackground();

// Periodically change flying flags
setInterval(() => {
    const flags = document.querySelectorAll('.flying-flag');
    if (flags.length > 0) {
        flags[0].remove();
        createFlyingFlags(1);
    }
}, 5000);

// Add more sparkles periodically
setInterval(() => {
    createSparkles(5);
}, 3000);

/* ===============================
   PATRIOTIC CTA
================================ */

(function renderPatrioticCTA() {
    const mount = document.getElementById("heroThemeCTA");
    if (!mount) return;

    const today = new Date();
    const month = today.getMonth() + 1; // 1 = January
    const day = today.getDate();
    
    let festivalName = "Republic Day";
    let festivalDate = "26th January";
    
    if (month === 8 && day === 15) {
        festivalName = "Independence Day";
        festivalDate = "15th August";
    }

    mount.innerHTML = `
        <div class="patriotic-cta">
            <div>
                <strong> Celebrate ${festivalName}!</strong>
                <span>Special discounts on national pride products</span>
            </div>
            <button>Explore Offers</button>
        </div>
    `;
    
    const patrioticButton = mount.querySelector('button');
    if (patrioticButton) {
        patrioticButton.addEventListener('click', function() {
            createFireworksBurst(this);
            console.log('Patriotic CTA clicked!');
            // window.location.href = '/patriotic-offers';
        });
    }
})();

/* ===============================
   FIREWORKS BURST EFFECT
================================ */

function createFireworksBurst(element) {
    const rect = element.getBoundingClientRect();
    const x = rect.left + rect.width / 2;
    const y = rect.top;
    
    // Create multiple bursts in tricolor
    createSingleBurst(x, y, flagColors.saffron, 8);
    setTimeout(() => createSingleBurst(x - 30, y, flagColors.white, 8), 150);
    setTimeout(() => createSingleBurst(x + 30, y, flagColors.green, 8), 300);
    
    // Create Ashoka Chakra burst
    setTimeout(() => {
        createChakraBurst(x, y);
    }, 500);
}

function createSingleBurst(x, y, color, count) {
    for (let i = 0; i < count; i++) {
        const particle = document.createElement("div");
        particle.style.position = "fixed";
        particle.style.left = x + "px";
        particle.style.top = y + "px";
        particle.style.width = "4px";
        particle.style.height = "4px";
        particle.style.backgroundColor = color;
        particle.style.borderRadius = "50%";
        particle.style.zIndex = "9999";
        particle.style.pointerEvents = "none";
        
        const angle = (i * 360 / count) * Math.PI / 180;
        const distance = 60;
        const tx = Math.cos(angle) * distance;
        const ty = Math.sin(angle) * distance;
        const duration = 0.8 + Math.random() * 0.4;
        
        particle.style.animation = `fireworkMove ${duration}s ease-out forwards`;
        
        // Create keyframes for animation
        const style = document.createElement('style');
        style.textContent = `
            @keyframes fireworkMove {
                0% {
                    transform: translate(0, 0) scale(1);
                    opacity: 1;
                }
                100% {
                    transform: translate(${tx}px, ${ty}px) scale(0);
                    opacity: 0;
                }
            }
        `;
        document.head.appendChild(style);
        
        document.body.appendChild(particle);
        
        setTimeout(() => {
            if (particle.parentNode) {
                particle.parentNode.removeChild(particle);
            }
        }, duration * 1000);
    }
}

function createChakraBurst(x, y) {
    // Create 24 particles for Ashoka Chakra
    for (let i = 0; i < 24; i++) {
        const spoke = document.createElement("div");
        spoke.style.position = "fixed";
        spoke.style.left = x + "px";
        spoke.style.top = y + "px";
        spoke.style.width = "2px";
        spoke.style.height = "20px";
        spoke.style.backgroundColor = flagColors.blue;
        spoke.style.zIndex = "9999";
        spoke.style.pointerEvents = "none";
        spoke.style.transformOrigin = "50% 100%";
        
        const angle = (i * 15) * Math.PI / 180;
        const distance = 40;
        const tx = Math.cos(angle) * distance;
        const ty = Math.sin(angle) * distance;
        const duration = 1.2;
        
        spoke.style.animation = `chakraSpoke ${duration}s ease-out forwards`;
        spoke.style.transform = `rotate(${i * 15}deg)`;
        
        // Create keyframes
        const style = document.createElement('style');
        style.textContent = `
            @keyframes chakraSpoke {
                0% {
                    transform: rotate(${i * 15}deg) translateY(0) scaleY(1);
                    opacity: 1;
                }
                100% {
                    transform: rotate(${i * 15}deg) translateY(${distance}px) scaleY(0);
                    opacity: 0;
                }
            }
        `;
        document.head.appendChild(style);
        
        document.body.appendChild(spoke);
        
        setTimeout(() => {
            if (spoke.parentNode) {
                spoke.parentNode.removeChild(spoke);
            }
        }, duration * 1000);
    }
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