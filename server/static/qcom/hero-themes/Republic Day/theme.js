/* ===============================
   REPUBLIC DAY THEME
   Patriotic theme with flag, chakra, and national elements
================================ */

// Republic Day colors - National flag colors
const republicColors = [
    "#FF9933", "#FFFFFF", "#138808", "#000080",
    "#FFD700", "#C0C0C0", "#FF4500", "#1E90FF"
];

// Patriotic elements
const patrioticElements = ['dove', 'balloon', 'star', 'firework'];

function createFlag() {
    const container = document.querySelector(".hero-banner");
    if (!container) return;
    
    // Create flag container
    const flagDiv = document.createElement("div");
    flagDiv.className = "flag-container";
    
    // Add flag pole
    const flagPole = document.createElement("div");
    flagPole.className = "flag-pole";
    flagDiv.appendChild(flagPole);
    
    // Add flag waves (saffron, white, green)
    for (let i = 1; i <= 3; i++) {
        const flagWave = document.createElement("div");
        flagWave.className = `flag-wave`;
        flagDiv.appendChild(flagWave);
    }
    
    // Add Ashoka Chakra
    const chakra = document.createElement("div");
    chakra.className = "ashoka-chakra";
    
    // Create 24 spokes for Ashoka Chakra
    for (let i = 1; i <= 24; i++) {
        const spoke = document.createElement("div");
        spoke.className = "spoke";
        chakra.appendChild(spoke);
    }
    
    flagDiv.appendChild(chakra);
    
    // Add flag glow
    const glow = document.createElement("div");
    glow.className = "flag-glow";
    flagDiv.appendChild(glow);
    
    container.appendChild(flagDiv);
}

function createFireworks(count) {
    const container = document.querySelector(".hero-banner");
    if (!container) return;
    
    for (let i = 0; i < count; i++) {
        const firework = document.createElement("div");
        firework.className = "firework-spark";
        
        const left = Math.random() * 100;
        const delay = Math.random() * 2;
        const duration = Math.random() * 2 + 1;
        const sparkX = (Math.random() * 100 - 50) + "px";
        const colors = ["#FF9933", "#FFFFFF", "#138808", "#FFD700"];
        
        firework.style.left = left + "%";
        firework.style.top = Math.random() * 50 + 20 + "%";
        firework.style.animationDelay = delay + "s";
        firework.style.animationDuration = duration + "s";
        firework.style.setProperty("--spark-x", sparkX);
        firework.style.backgroundColor = colors[Math.floor(Math.random() * colors.length)];
        
        container.appendChild(firework);
    }
}

function createPatrioticElements(count) {
    const container = document.querySelector(".hero-banner");
    if (!container) return;
    
    for (let i = 0; i < count; i++) {
        const element = document.createElement("div");
        element.className = "republic-element";
        
        const elementType = patrioticElements[Math.floor(Math.random() * patrioticElements.length)];
        const size = elementType === 'star' ? 8 : 
                     elementType === 'firework' ? 4 : 
                     elementType === 'balloon' ? 12 : 10;
        
        const left = Math.random() * 100;
        const delay = Math.random() * 5;
        const duration = Math.random() * 10 + 8;
        const colors = {
            'dove': "#FFFFFF",
            'balloon': ["#FF9933", "#FFFFFF", "#138808"][Math.floor(Math.random() * 3)],
            'star': "#FFD700",
            'firework': "#FF4500"
        };
        
        if (elementType === 'star') {
            element.innerHTML = "?";
            element.style.fontSize = size + "px";
            element.style.color = colors[elementType];
            element.style.background = "none";
            element.style.borderRadius = "0";
        } else {
            element.style.left = left + "%";
            element.style.width = size + "px";
            element.style.height = size + "px";
            element.style.backgroundColor = colors[elementType];
            
            if (elementType === 'balloon') {
                element.style.borderRadius = "50%";
            }
        }
        
        element.style.left = left + "%";
        element.style.animationDelay = delay + "s";
        element.style.animationDuration = duration + "s";
        
        container.appendChild(element);
    }
}

function createFlyingDoves(count) {
    const container = document.querySelector(".hero-banner");
    if (!container) return;
    
    for (let i = 0; i < count; i++) {
        const doveContainer = document.createElement("div");
        doveContainer.className = "republic-dove";
        doveContainer.innerHTML = "???";
        
        const delay = Math.random() * 10;
        const duration = Math.random() * 20 + 20;
        const left = Math.random() * 100;
        
        doveContainer.style.left = left + "%";
        doveContainer.style.animationDelay = delay + "s";
        doveContainer.style.animationDuration = duration + "s";
        doveContainer.style.color = "#FFFFFF";
        
        container.appendChild(doveContainer);
    }
}

function createPatrioticBalloons(count) {
    const container = document.querySelector(".hero-banner");
    if (!container) return;
    
    for (let i = 0; i < count; i++) {
        const balloon = document.createElement("div");
        balloon.className = "republic-balloon";
        
        const left = Math.random() * 90 + 5;
        const top = Math.random() * 60 + 10;
        const delay = Math.random() * 3;
        const duration = Math.random() * 4 + 2;
        const balloonColors = ["#FF9933", "#FFFFFF", "#138808", "#000080", "#FFD700"];
        
        balloon.style.left = left + "%";
        balloon.style.top = top + "%";
        balloon.style.animationDelay = delay + "s";
        balloon.style.animationDuration = duration + "s";
        balloon.style.backgroundColor = balloonColors[Math.floor(Math.random() * balloonColors.length)];
        
        container.appendChild(balloon);
    }
}

function createLotusFlowers(count) {
    const container = document.querySelector(".hero-banner");
    if (!container) return;
    
    for (let i = 0; i < count; i++) {
        const lotus = document.createElement("div");
        lotus.className = "lotus-flower";
        
        const left = Math.random() * 100;
        const delay = Math.random() * 3;
        
        lotus.style.left = left + "%";
        lotus.style.bottom = "0px";
        lotus.style.animationDelay = delay + "s";
        lotus.style.backgroundColor = "#FFC0CB";
        
        container.appendChild(lotus);
    }
}

function createPatrioticBeats() {
    const container = document.querySelector(".hero-banner");
    if (!container) return;
    
    // Create periodic patriotic beats
    setInterval(() => {
        const beat = document.createElement("div");
        beat.className = "patriotic-beat";
        
        const left = Math.random() * 100;
        const top = Math.random() * 100;
        const colors = ["#FF9933", "#138808", "#000080"];
        
        beat.style.left = left + "%";
        beat.style.top = top + "%";
        beat.style.borderColor = colors[Math.floor(Math.random() * colors.length)];
        
        container.appendChild(beat);
        
        // Remove after animation
        setTimeout(() => {
            if (beat.parentNode) {
                beat.parentNode.removeChild(beat);
            }
        }, 2000);
    }, 3000);
}

/* EXECUTE ALL EFFECTS IMMEDIATELY */
createFlag();
createFireworks(25);
createPatrioticElements(20);
createFlyingDoves(5);
createPatrioticBalloons(8);
createLotusFlowers(6);
createPatrioticBeats();

// Periodically add more fireworks
setInterval(() => {
    createFireworks(8);
}, 3000);

// Periodically add more patriotic elements
setInterval(() => {
    createPatrioticElements(3);
}, 5000);

/* ===============================
   REPUBLIC DAY CTA
================================ */

(function renderRepublicCTA() {
    const mount = document.getElementById("heroThemeCTA");
    if (!mount) return;

  mount.innerHTML = `
    <div class="republic-cta">
        <div>
            <strong><span class="mini-flag"></span> Celebrate Republic Day!</strong>
            <span>Get patriotic decor, flags & special offers upto 50% off</span>
        </div>
        <button class="republic-cta-btn">Patriotic Deals</button>
    </div>
`;
    const republicButton = mount.querySelector(".republic-cta-btn");

    if (republicButton) {
        republicButton.addEventListener("click", function () {
            // Optional visual effect
            if (typeof createPatrioticEffect === "function") {
                createPatrioticEffect(this);
            }

            // Small delay so animation is visible
            setTimeout(() => {
                window.location.href = "/qcom/offers";
            }, 250);
        });
    }
})();

/* ===============================
   PATRIOTIC EFFECT ON BUTTON CLICK
================================ */

function createPatrioticEffect(element) {
    const rect = element.getBoundingClientRect();
    const x = rect.left + rect.width / 2;
    const y = rect.top + rect.height / 2;
    
    // Create patriotic burst
    const burstCount = 24;
    
    for (let i = 0; i < burstCount; i++) {
        const particle = document.createElement("div");
        particle.className = "firework-spark";
        particle.style.position = "fixed";
        particle.style.left = x + "px";
        particle.style.top = y + "px";
        particle.style.width = "6px";
        particle.style.height = "6px";
        particle.style.zIndex = "9999";
        
        const colors = ["#FF9933", "#FFFFFF", "#138808"];
        particle.style.backgroundColor = colors[Math.floor(Math.random() * colors.length)];
        particle.style.borderRadius = "50%";
        
        const angle = (i * 360 / burstCount) * Math.PI / 180;
        const distance = 60;
        const tx = Math.cos(angle) * distance + "px";
        const ty = Math.sin(angle) * distance + "px";
        const duration = Math.random() * 0.5 + 0.5;
        
        particle.style.setProperty("--spark-x", tx);
        particle.style.animation = `fireworkExplode ${duration}s ease-out forwards`;
        particle.style.animationDelay = "0s";
        
        document.body.appendChild(particle);
        
        // Remove after animation
        setTimeout(() => {
            if (particle.parentNode) {
                particle.parentNode.removeChild(particle);
            }
        }, duration * 1000);
    }
    
    // Create a confetti shower
    setTimeout(() => {
        for (let i = 0; i < 12; i++) {
            const confetti = document.createElement("div");
            confetti.className = "republic-element";
            confetti.style.position = "fixed";
            confetti.style.left = x + "px";
            confetti.style.top = y + "px";
            confetti.style.width = "8px";
            confetti.style.height = "8px";
            confetti.style.zIndex = "9998";
            
            const confettiColors = ["#FF9933", "#FFFFFF", "#138808", "#FFD700"];
            confetti.style.backgroundColor = confettiColors[Math.floor(Math.random() * confettiColors.length)];
            
            if (i % 3 === 0) {
                confetti.innerHTML = "?";
                confetti.style.color = "#FFD700";
                confetti.style.background = "none";
                confetti.style.fontSize = "10px";
            }
            
            confetti.style.animation = `elementFly ${Math.random() * 2 + 1}s ease-out forwards`;
            
            document.body.appendChild(confetti);
            
            setTimeout(() => {
                if (confetti.parentNode) {
                    confetti.parentNode.removeChild(confetti);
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