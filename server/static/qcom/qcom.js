// ===============================
// STORES
// ===============================
function loadStores() {
    fetch("/qcom/stores")
        .then(res => res.json())
        .then(data => {
            const container = document.getElementById("store-list");
            container.innerHTML = "";

            if (data.length === 0) {
                container.innerHTML = "<p>No stores available</p>";
                return;
            }

            data.forEach(store => {
                const div = document.createElement("div");
                div.className = "store-card";
                div.innerHTML = `
                    <h3>${store.name}</h3>
                    <p>Pincode: ${store.pincode}</p>
                    <button onclick="selectStore(${store.id})">
                        Shop Now
                    </button>
                `;
                container.appendChild(div);
            });
        });
}

function selectStore(storeId) {
    const currentStore = localStorage.getItem("qcom_store_id");

    // Clear cart ONLY if switching stores
    if (currentStore && currentStore !== String(storeId)) {
        localStorage.removeItem("qcom_cart");
        localStorage.removeItem("qcom_bill");
    }

    localStorage.setItem("qcom_store_id", storeId);
    window.location.href = "/qcom/products";
}

function loadProducts({ categoryId = null, festivalId = null, limit = 24 } = {}) {
    const storeId = localStorage.getItem("qcom_store_id");
    if (!storeId) {
        window.location.href = "/";
        return;
    }

    let url = `/qcom/api/products/${storeId}`;
    const params = [];

    if (categoryId) params.push(`category_id=${categoryId}`);
    if (festivalId) params.push(`festival_id=${festivalId}`);

    params.push(`limit=${limit}`);
    params.push(`random=1`);

    if (params.length) {
        url += "?" + params.join("&");
    }

    fetch(url)
        .then(res => res.json())
        .then(products => {
            const container = document.getElementById("product-list");
            if (!container) return;

            container.innerHTML = "";

            if (!products.length) {
                container.innerHTML = "<p>No products available</p>";
                return;
            }

            products.forEach(p => {
                const imgUrl = p.image
                    ? `/static/uploads/products/${p.image}`
                    : `/static/qcom/no-image.webp`;

                /* -------- PRICE -------- */
                const priceHtml = p.offer_active === "Y"
                    ? `
                        <div class="product-price-wrap">
                            <span class="price-final">₹${p.final_price}</span>
                            <span class="price-original">₹${p.price}</span>
                        </div>
                      `
                    : `
                        <div class="product-price-wrap">
                            <span class="price-final">₹${p.price}</span>
                        </div>
                      `;

                /* -------- OFFER BADGE -------- */
                const offerBadge = p.offer_active === "Y"
                    ? `
                        <div class="product-offer-badge">
                            ${p.offer_type === "PERCENT"
                                ? `${p.offer_value}% OFF`
                                : `₹${p.offer_value} OFF`}
                        </div>
                      `
                    : "";

                /* -------- CART BUTTON WRAPPER -------- */
                const btn = p.stock_qty > 0
                    ? `
                        <div class="cart-btn-wrapper"
                            data-product-id="${p.id}"
                            data-name="${p.name.replace(/"/g, "&quot;")}"
                            data-price="${p.price}"
                            data-final-price="${p.final_price ?? p.price}"
                            data-image="${imgUrl}">
                        </div>
                      `
                    : `<button disabled class="out-of-stock">Out of Stock</button>`;

                container.innerHTML += `
                    <div class="product-card">
                        <div class="product-image-wrap">
                            ${offerBadge}
                            <a href="/qcom/product/${p.id}">
                                <img src="${imgUrl}" loading="lazy">
                            </a>
                        </div>

                        <h4>${p.name}</h4>
                        ${priceHtml}
                        ${btn}
                    </div>
                `;
            });

            /* 🔑 IMPORTANT */
            refreshAllCartButtons();
        })
        .catch(err => console.error("Product load error:", err));
}


function loadCategories() {
    fetch("/qcom/api/categories")
        .then(res => res.json())
        .then(categories => {
            const container = document.getElementById("category-list");
            container.innerHTML = "";

            /* =====================
               ALL CATEGORY
            ===================== */
            /* =====================
   ALL CATEGORY
===================== */
const all = document.createElement("div");
all.className = "blinkit-icon-category active";
all.innerHTML = `
    <div class="icon-wrap">
        <img src="/static/icons/categories/all.svg" alt="All">
    </div>
    <span>All</span>
`;
all.onclick = () => {
    setActiveCategory(all);
    loadProducts();   // 🔑 no filter
};
container.appendChild(all);


            /* =====================
               OTHER CATEGORIES
            ===================== */
            categories.forEach(cat => {
                let imgPath = "/static/icons/default.svg";

                if (cat.image) {
                    if (cat.image.toLowerCase().endsWith(".svg")) {
                        // New SVG icon system
                        imgPath = `/static/icons/categories/${cat.image}`;
                    } else {
                        // Old uploaded image system
                        imgPath = `/static/uploads/categories/${cat.image}`;
                    }
                }

                const div = document.createElement("div");
                div.className = "blinkit-icon-category";
                div.innerHTML = `
                    <div class="icon-wrap">
                        <img src="${imgPath}"
                             alt="${cat.name}"
                             onerror="this.src='/static/icons/default.svg'">
                    </div>
                    <span>${cat.name}</span>
                `;

                div.onclick = () => {
    setActiveCategory(div);
    scrollToCategory(cat.id);
};


                container.appendChild(div);
            });
        })
        .catch(err => {
            console.error("Category load error:", err);
        });
}


function scrollToCategory(categoryId) {
    const target = document.getElementById(`category-${categoryId}`);
    if (!target) return;

    // 🔑 dynamically calculate sticky search height
    const stickyWrapper = document.querySelector(".sticky-search-wrapper");
    const offset = stickyWrapper ? stickyWrapper.offsetHeight : 0;

    const elementTop = target.getBoundingClientRect().top;
    const scrollTop = window.pageYOffset || document.documentElement.scrollTop;

    const finalPosition = elementTop + scrollTop - offset - 180; // small breathing gap

    window.scrollTo({
        top: finalPosition,
        behavior: "smooth"
    });
}



function setActiveCategory(activeDiv) {
    document
        .querySelectorAll(".blinkit-icon-category")
        .forEach(c => c.classList.remove("active"));

    activeDiv.classList.add("active");
}


function addToCart(id, name, price, finalPrice = null, image = null) {
    const cartKey = getCartKey();
    let cart = JSON.parse(localStorage.getItem(cartKey) || "[]");

    const sellingPrice = finalPrice !== null ? finalPrice : price;
    const existing = cart.find(i => i.id === id);

    if (existing) {
        existing.qty += 1;
    } else {
        cart.push({
            id,
            name,
            price,
            final_price: sellingPrice,
            image: image || "/static/images/no-image.png",
            qty: 1
        });
    }

    localStorage.setItem(cartKey, JSON.stringify(cart));

    refreshAllCartButtons();

    if (typeof loadCart === "function") loadCart();
    if (typeof updateMiniCartFromStorage === "function") {
        updateMiniCartFromStorage();
    }
}


function addToCartVariant(id, name, basePrice, finalPrice, image, variantId, variantPrice, variantLabel) {
    const cartKey = getCartKey();
    let cart = JSON.parse(localStorage.getItem(cartKey) || "[]");

    const sellingPrice = parseFloat(variantPrice);

    // 🔑 UNIQUE KEY = product + variant
    const existing = cart.find(i =>
        i.id === id &&
        (i.variant_id || null) === (variantId || null)
    );

    if (existing) {
        existing.qty += 1;
    } else {
        cart.push({
            id,
            name,
            price: basePrice,
            final_price: sellingPrice,
            image: image || "/static/images/no-image.png",
            qty: 1,

            // 🔑 VARIANT DATA
            variant_id: variantId,
            variant_label: variantLabel,
            variant_price: sellingPrice
        });
    }

    localStorage.setItem(cartKey, JSON.stringify(cart));

    refreshAllCartButtons();

    if (typeof loadCart === "function") loadCart();
    if (typeof updateMiniCartFromStorage === "function") {
        updateMiniCartFromStorage();
    }
}


document.addEventListener("click", function(e) {

    console.log("🟡 CLICK:", e.target);

     // ✅ LET VARIANT POPUP CONFIRM HANDLE ITSELF
    if (e.target.id === "variantPopupConfirm") {
        console.log("🟢 Popup confirm click – skipping global handler");
        return;
    }

    const wrapper = e.target.closest(".cart-btn-wrapper");
    console.log("🟡 wrapper:", wrapper);

    if (!wrapper) {
        console.log("🔴 EXIT: no cart-btn-wrapper found");
        return;
    }

const pdpWrapper =
    wrapper.classList.contains("pdp-cart-btn") ||
    wrapper.classList.contains("pdp-cart-btn-desktop");

const listingWrapper =
    wrapper.classList.contains("listing-cart-btn");



// 🔥 BLOCK ONLY IF STOCK IS EXPLICITLY SET AND ZERO
if (
    wrapper.dataset.stock !== undefined &&
    Number(wrapper.dataset.stock) <= 0
) {
    e.preventDefault();
    return;
}



    const addBtn = e.target.closest(".pdp-add-btn, .add-btn");
    const plusBtn = e.target.closest(".pdp-plus");
    const minusBtn = e.target.closest(".pdp-minus");

    const id = wrapper.dataset.productId;
    const name = wrapper.dataset.name;
    const price = wrapper.dataset.price;
    const finalPrice = wrapper.dataset.finalPrice;
    const image = wrapper.dataset.image;

    const variantId = wrapper.dataset.variantId || "";
    const variantPrice = wrapper.dataset.variantPrice || null;
    const variantLabel = wrapper.dataset.variantLabel || "";

let hasRealVariants = false;
let variantsArr = [];

try {
    variantsArr = JSON.parse(wrapper.dataset.variants || "[]");

    // 🔑 REAL VARIANTS = NOT BASE
    hasRealVariants = variantsArr.some(v =>
        v.id && !String(v.id).startsWith("BASE-")
    );

} catch (e) {
    hasRealVariants = false;
}

// ===============================
// AUTO BASE MODE (NO REAL VARIANTS)
// ===============================
if (!hasRealVariants) {
    wrapper.dataset.variantId = "";
    wrapper.dataset.variantPrice = "";
    wrapper.dataset.variantLabel = "";
}


    const variantSelect = document.getElementById("variantSelect");

    // ===============================
    // PDP: BLOCK ADD IF VARIANT NOT SELECTED
    // ===============================
 const baseSelected = wrapper.dataset.baseSelected === "1";

if (
    pdpWrapper &&
    addBtn &&
    variantSelect &&
    hasRealVariants &&
    !variantId &&
    !baseSelected
) {
    openVariantPopup("add");
    return;
}



if (
    pdpWrapper &&
    plusBtn &&
    variantSelect &&
    hasRealVariants &&
    !variantId &&
    !baseSelected
) {
    openVariantPopup("plus");
    return;
}



    // ===============================
    // LISTING (SEARCH): OPEN VARIANT POPUP
    // ===============================
if (
    addBtn &&
    hasRealVariants &&
    !variantId &&
    !baseSelected
) {
    // ✅ ALWAYS remember which product opened the popup
    activeListingWrapper = wrapper;

    openListingVariantPopup(wrapper);
    return;
}



    // ===============================
    // ADD
    // ===============================
    if (addBtn) {
        if (variantId && variantPrice) {
            addToCartVariant(id, name, price, finalPrice, image,
                             variantId, variantPrice, variantLabel);
        } else {
            addToCart(id, name, price, finalPrice, image);
        }
        refreshAllCartButtons();
        return;
    }

    // ===============================
    // PLUS
    // ===============================
    if (plusBtn) {
        updateQty(id, variantId, 1);
        refreshAllCartButtons();
        return;
    }

    // ===============================
    // MINUS
    // ===============================
    if (minusBtn) {
        updateQty(id, variantId, -1);
        refreshAllCartButtons();
        return;
    }
});


function updateMiniCartFromStorage() {

    const cartKey = getCartKey();
    let cart = JSON.parse(localStorage.getItem(cartKey) || "[]");

    cart = cart.filter(item => item && item.qty && item.qty > 0);
    localStorage.setItem(cartKey, JSON.stringify(cart));

    let totalQty = 0;
    cart.forEach(item => totalQty += item.qty);

    // 🔑 ALWAYS sync bottom nav badge FIRST
    const bottomBadge = document.getElementById("bottomNavCartBadge");
    if (bottomBadge) {
        if (totalQty > 0) {
            bottomBadge.innerText = totalQty;
            bottomBadge.classList.remove("hidden");
        } else {
            bottomBadge.innerText = "0";
            bottomBadge.classList.add("hidden");
        }
    }

    // ===============================
    // MINI CART (ONLY IF EXISTS)
    // ===============================
    const floatingCart = document.getElementById("floatingCart");
    const badge = document.getElementById("floatingCartBadge");

    if (!floatingCart || !badge) return;

    if (totalQty === 0) {
        floatingCart.classList.remove("visible");
        floatingCart.classList.add("hidden");
        badge.innerText = "0";
        return;
    }

    badge.innerText = totalQty;

    floatingCart.classList.remove("hidden");

    requestAnimationFrame(() => {
        floatingCart.classList.add("visible");
    });

    floatingCart.classList.remove("pulse");
    void floatingCart.offsetWidth;
    floatingCart.classList.add("pulse");
}




function migrateGuestCartToUser(userId) {
    const guestKey = "qcom_cart_guest";
    const userKey = `qcom_cart_user_${userId}`;

    const guestCart = JSON.parse(localStorage.getItem(guestKey) || "[]");
    const userCart = JSON.parse(localStorage.getItem(userKey) || "[]");

    if (guestCart.length === 0) return;

    // Merge carts (by product id)
    guestCart.forEach(gItem => {
        const existing = userCart.find(uItem => uItem.id === gItem.id);
        if (existing) {
            existing.qty += gItem.qty;
        } else {
            userCart.push(gItem);
        }
    });

    // Save merged cart
    localStorage.setItem(userKey, JSON.stringify(userCart));

    // Remove guest cart
    localStorage.removeItem(guestKey);
}


function onVariantChange() {
    const sel = document.getElementById("variantSelect");
    const opt = sel.options[sel.selectedIndex];
    if (!opt) return;

    const price = parseFloat(opt.dataset.price);
    const stock = parseInt(opt.dataset.stock || "0");
    const label = opt.textContent;

    const cartBtn = document.querySelector(".pdp-cart-btn");
    if (!cartBtn) return;

    cartBtn.dataset.variantId = opt.value;
    cartBtn.dataset.variantPrice = price;
    cartBtn.dataset.finalPrice = price;
    cartBtn.dataset.variantLabel = label;

    const addBtn = cartBtn.querySelector(".pdp-add-btn");
    const qtyGroup = cartBtn.querySelector(".pdp-qty-group");

    // ===============================
    // 🔥 VARIANT OUT OF STOCK
    // ===============================
    if (stock <= 0) {
        addBtn?.classList.add("hidden");
        qtyGroup?.classList.add("hidden");

        if (!cartBtn.querySelector(".pdp-out-of-stock")) {
            const msg = document.createElement("div");
            msg.className = "pdp-out-of-stock";
            msg.innerText = "Out of Stock";
            cartBtn.appendChild(msg);
        }
        return;
    }

    // ===============================
    // VARIANT IN STOCK
    // ===============================
    cartBtn.querySelector(".pdp-out-of-stock")?.remove();

    refreshAllCartButtons();
}



function getCartKey() {
    const user = localStorage.getItem("qcom_user_id");
    return user ? `qcom_cart_user_${user}` : "qcom_cart_guest";
}



// ===============================
// FESTIVALS (BLINKIT STYLE)
// ===============================
function loadFestivals() {
    fetch("/qcom/api/festivals")
        .then(res => res.json())
        .then(festivals => {
            const container = document.getElementById("festival-list");
            container.innerHTML = "";

            if (!festivals.length) return;

            festivals.forEach(f => {
                const div = document.createElement("div");
                div.className = "festival-card";

                div.style.backgroundImage = `
                    linear-gradient(
                        to top,
                        rgba(0,0,0,0.55),
                        rgba(0,0,0,0.15),
                        rgba(0,0,0,0)
                    ),
                    url('/static/uploads/festivals/${f.image}')
                `;

                div.innerHTML = `
                    <div class="festival-content">
                        <h4>${f.name}</h4>
                    </div>
                `;

                div.onclick = () => {
                    setActiveFestival(div);
                    loadFestivalProducts(f.id);
                };

                container.appendChild(div);
            });
        })
        .catch(err => console.error("Festival load error:", err));
}

function setActiveFestival(activeDiv) {
    document
        .querySelectorAll(".festival-card")
        .forEach(c => c.classList.remove("active"));

    activeDiv.classList.add("active");
}

function resetHomeView() {
    document.getElementById("heroSection")?.classList.remove("hidden");
    document.getElementById("categorySection")?.classList.remove("hidden");
    document.getElementById("recommendedSection")?.classList.remove("hidden");
    document.getElementById("productsSection")?.classList.remove("hidden");

    document.getElementById("festivalResultsSection")?.classList.add("hidden");
    document.getElementById("searchResultsSection")?.classList.add("hidden");

    // Optional: clear active festival highlight
    document
        .querySelectorAll(".festival-card.active")
        .forEach(c => c.classList.remove("active"));
}



function loadFestivalProducts(festivalId) {
    const storeId = localStorage.getItem("qcom_store_id");
    if (!storeId) return;

    const hero = document.getElementById("heroSection");
    const categorySection = document.getElementById("categorySection");
    const subcategorySection = document.getElementById("subcategorySection");
    const categoryTree = document.getElementById("categoryTreeSection");
    const recommended = document.getElementById("recommendedSection");
    const products = document.getElementById("productsSection");
    const searchSection = document.getElementById("searchResultsSection");
    const bigSaleSection = document.getElementById("bigSaleSection"); // ✅ ADD

    /* ===============================
       HIDE EVERYTHING (MATCH SEARCH)
    =============================== */
    hero?.classList.add("hidden");
    categorySection?.classList.add("hidden");
    subcategorySection?.classList.add("hidden");
    categoryTree?.classList.add("hidden");
    recommended?.classList.add("hidden");
    products?.classList.add("hidden");
    searchSection?.classList.add("hidden");
    bigSaleSection?.classList.add("hidden"); // ✅ ADD

    /* ===============================
       SHOW FESTIVAL RESULTS
    =============================== */
    const festivalSection = document.getElementById("festivalResultsSection");
    const festivalGrid = document.getElementById("festival-results");

    festivalSection?.classList.remove("hidden");
    document.body.classList.add("festival-active");

    // 🔑 force correct grid context
    festivalGrid.className = "product-grid";
    festivalGrid.innerHTML = "";

    fetch(`/qcom/api/products/${storeId}?festival_id=${festivalId}`)
        .then(res => res.json())
        .then(products => {

            if (!products || products.length === 0) {
                festivalGrid.innerHTML = `
                    <p style="padding:12px;color:#64748b">
                        No products available
                    </p>
                `;
                return;
            }

            /* ===============================
               SAME RENDERER AS SEARCH
            =============================== */
            festivalGrid.innerHTML =
                products.map(renderProductCard).join("");

            /* ===============================
               REQUIRED FOR CART BUTTONS
            =============================== */
            refreshAllCartButtons();
        })
        .catch(err => {
            console.error("Festival product load error:", err);
        });
}




// ===============================
// MENU + LOGIN STATE (JS CONTROLLED)
// ===============================

document.addEventListener("DOMContentLoaded", () => {
    const menuBtn = document.getElementById("menuBtn");
    const menuDropdown = document.getElementById("menuDropdown");

    if (!menuBtn || !menuDropdown) return;

    // Toggle menu
    menuBtn.addEventListener("click", (e) => {
    e.stopPropagation();

    if (window.innerWidth <= 768) {
        openMobileMenu();
    } else {
        menuDropdown.classList.toggle("hidden");
        menuBtn.classList.toggle("active");
    }
});

    // Prevent menu clicks from bubbling
    menuDropdown.addEventListener("click", (e) => {
        e.stopPropagation();
    });

    // Close menu when clicking outside
   document.addEventListener("click", (e) => {

    // 🔑 Desktop only
    if (window.innerWidth > 768) {
        if (!menuDropdown.contains(e.target) && !menuBtn.contains(e.target)) {
            menuDropdown.classList.add("hidden");
        }
    }

});


    // Initial header sync on page load
    refreshHeaderUI();
});


// ===============================
// HEADER UI SYNC (MENU + AVATAR)
// ===============================

function refreshHeaderUI() {
    fetch("/qcom/check-login", {
        credentials: "same-origin"
    })
    .then(res => res.json())
    .then(data => {
        const menuDropdown = document.getElementById("menuDropdown");
        const avatar = document.getElementById("userAvatar");

        if (!menuDropdown || !avatar) return;

        if (data.logged_in) {
            menuDropdown.innerHTML = `
                <a href="/qcom/account">My Account</a>
                <a href="/qcom/orders">Orders</a>
                <a href="/qcom/addresses">Addresses</a>
                <a href="/qcom/help">Help</a>
                <a href="/privacy-policy">Privacy Policy</a>
<a href="/qcom/terms">Terms & Conditions</a>

                <a href="/qcom/logout">Logout</a>
            `;

            if (data.name) {
                const parts = data.name.trim().split(" ");
                const initials =
                    parts[0][0] + (parts.length > 1 ? parts[1][0] : "");

                avatar.innerHTML = `
                    <span class="avatar-text">
                        ${initials.toUpperCase()}
                    </span>
                `;
            }

        } else {
            menuDropdown.innerHTML = `
                <a href="#" onclick="openLoginModal(); return false;">
                    Login / Sign Up
                </a>
                <a href="/privacy-policy">Privacy Policy</a>
<a href="/qcom/terms">Terms & Conditions</a>

            `;

            avatar.innerHTML = `
                <svg
                        class="avatar-icon"
                        viewBox="0 0 24 24"
                        aria-hidden="true"
                    >
                        <path d="M12 12c2.76 0 5-2.24 5-5s-2.24-5-5-5-5 2.24-5 5 2.24 5 5 5zm0 2c-3.33 0-10 1.67-10 5v3h20v-3c0-3.33-6.67-5-10-5z"/>
                    </svg>
            `;
        }

        /* 🔑 MOBILE SIDEBAR AUTO-CLOSE */
        menuDropdown.querySelectorAll("a").forEach(link => {
    link.addEventListener("click", (e) => {

        if (window.innerWidth <= 768) {
            // 🔑 allow browser to register navigation first
            setTimeout(() => {
                closeMobileMenu();
            }, 50);
        }

    });
});


    })
    .catch(err => {
        console.error("Header refresh failed:", err);
    });
}


function openMobileMenu() {
    const menuDropdown = document.getElementById("menuDropdown");
    if (!menuDropdown) return;

    menuDropdown.classList.remove("hidden");
    menuDropdown.classList.add("open");

    document.body.classList.add("menu-open");

    const overlay = document.createElement("div");
    overlay.className = "menu-overlay";
    overlay.onclick = closeMobileMenu;

    document.body.appendChild(overlay);
}


function closeMobileMenu() {
    const menuDropdown = document.getElementById("menuDropdown");

    menuDropdown.classList.remove("open");
    menuDropdown.classList.add("hidden"); // ok now
    document.body.classList.remove("menu-open");

    document.querySelector(".menu-overlay")?.remove();
}


// ===============================
// LOGIN MODAL
// ===============================


function openLoginModal() {
    document.getElementById("loginModal")?.classList.remove("hidden");
}

function closeLoginModal() {
    document.getElementById("loginModal")?.classList.add("hidden");
}


// ===============================
// PASSWORD LOGIN
// ===============================

function submitLogin() {

    const mobile = document.getElementById("loginMobile").value.trim();
    const password = document.getElementById("loginPassword").value.trim();

    if (!mobile || !password) {
        alert("Please enter mobile and password");
        return;
    }

    fetch("/qcom/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ mobile, password })
    })
    .then(res => res.json())
    .then(data => {

        if (data.status === "success") {

            localStorage.setItem("qcom_user_id", data.user_id);

            // 🔥 notify android
            if (window.AndroidAuth && AndroidAuth.onLoginSuccess) {
                AndroidAuth.onLoginSuccess(String(data.user_id));
            }

            migrateGuestCartToUser?.(data.user_id);
            updateMiniCartFromStorage?.();
            closeLoginModal();

            setTimeout(() => {
                const ts = Date.now();
                window.location.href = "/qcom/products?login=" + ts;
            }, 1200);

        } else {
            alert(data.message || "Login failed");
        }
    })
    .catch(() => alert("Login failed"));
}






// ===============================
// CART MIGRATION ON RELOAD
// ===============================

document.addEventListener("DOMContentLoaded", () => {
    const user = localStorage.getItem("qcom_user_id");
    if (user && localStorage.getItem("qcom_cart_guest")) {
        if (typeof migrateGuestCartToUser === "function") {
            migrateGuestCartToUser(user);
        }
        if (typeof updateMiniCartFromStorage === "function") {
            updateMiniCartFromStorage();
        }
    }
});


// ===============================
// LIVE ORDER STATUS TRACKER
// ===============================

const STATUS_STEPS = [
    { key: "PLACED", label: "Order Placed" },
    { key: "CONFIRMED", label: "Confirmed" },
    { key: "PACKED", label: "Packed" },
    { key: "OUT_FOR_DELIVERY", label: "On the way" },
    { key: "DELIVERED", label: "Delivered" }
];


function getStepIndex(status) {
    return STATUS_STEPS.findIndex(s => s.key === status);
}




function showLoginLoader() {
    document.getElementById("loginLoader")?.classList.remove("hidden");
}

function hideLoginLoader() {
    document.getElementById("loginLoader")?.classList.add("hidden");
}






async function loadCategoryTree() {
    const res = await fetch("/qcom/api/category-tree");
    const data = await res.json();

    const container = document.getElementById("categoryTree");
    container.innerHTML = "";

    data.forEach(cat => {
        const section = document.createElement("div");
        section.className = "category-section";
        section.id = `category-${cat.id}`;   // 🔑 IMPORTANT

        section.innerHTML = `
            <h2 class="category-headline">${cat.name}</h2>
            <div class="subcategory-grid">
                ${cat.subcategories.map(sub => `
                    <div class="subcategory-card"
                         onclick="openSubcategory(${sub.id})">
                        <img src="${sub.image}" alt="${sub.name}">
                        <span>${sub.name}</span>
                    </div>
                `).join("")}
            </div>
        `;

        container.appendChild(section);
    });
}

function openSubcategory(subcategoryId) {
    window.location.href = `/qcom/subcategory/${subcategoryId}`;
}



function loadRecommendedProducts() {
    const storeId = localStorage.getItem("qcom_store_id");
    if (!storeId) return;

    fetch(`/qcom/api/recommended/${storeId}`)
        .then(res => res.json())
        .then(products => {
            const container = document.getElementById("recommended-product-list");
            if (!container) return;

            container.innerHTML = "";

            if (!products.length) {
                container.innerHTML = "<p>No recommendations yet</p>";
                return;
            }

            products.forEach(p => {
                const imgUrl = p.image
                    ? `/static/uploads/products/${p.image}`
                    : `/static/qcom/no-image.webp`;

                /* -------- PRICE -------- */
                const priceHtml = p.offer_active === "Y"
                    ? `
                        <div class="recommended-price-wrap">
                            <span class="price-final">₹${p.final_price}</span>
                            <span class="price-original">₹${p.price}</span>
                        </div>
                      `
                    : `
                        <div class="recommended-price-wrap">
                            <span class="price-final">₹${p.price}</span>
                        </div>
                      `;

                /* -------- OFFER BADGE -------- */
                const offerBadge = p.offer_active === "Y"
                    ? `
                        <div class="recommended-offer-badge">
                            ${p.offer_type === "PERCENT"
                                ? `${p.offer_value}% OFF`
                                : `₹${p.offer_value} OFF`}
                        </div>
                      `
                    : "";

                /* -------- CART BUTTON WRAPPER -------- */
                const btn = p.stock_qty > 0
                    ? `
                        <div class="cart-btn-wrapper"
                            data-product-id="${p.id}"
                            data-name="${p.name.replace(/"/g, "&quot;")}"
                            data-price="${p.price}"
                            data-final-price="${p.final_price ?? p.price}"
                            data-image="${imgUrl}">
                        </div>
                      `
                    : `<button disabled class="out-of-stock">Out of Stock</button>`;

                container.innerHTML += `
                    <div class="recommended-card">
                        <div class="recommended-image-wrap">
                            ${offerBadge}
                            <a href="/qcom/product/${p.id}">
                                <img src="${imgUrl}" loading="lazy">
                            </a>
                        </div>

                        <div class="recommended-info">
                            <h4>${p.name}</h4>
                            ${priceHtml}
                            ${btn}
                        </div>
                    </div>
                `;
            });

            /* 🔑 IMPORTANT */
            refreshAllCartButtons();
        })
        .catch(err => console.error("Recommended load error:", err));
}


//functions for add to cart button quantity

function getCartQty(productId, variantId = "") {
    const cart = JSON.parse(localStorage.getItem(getCartKey()) || "[]");

    const pid = String(productId);
    const vid = String(variantId || "");

    const item = cart.find(i =>
        String(i.id) === pid &&
        String(i.variant_id || "") === vid
    );

    return item ? item.qty : 0;
}


function renderPdpCartButton() {
    if (!document.body.classList.contains("pdp-page")) return;

    const wrappers = document.querySelectorAll(
        ".pdp-cart-btn, .pdp-cart-btn-desktop"
    );

    wrappers.forEach(wrapper => {
        const stock = parseInt(wrapper.dataset.stock || "0");

        const addBtn = wrapper.querySelector(".pdp-add-btn");
        const qtyGroup = wrapper.querySelector(".pdp-qty-group");

        // ===============================
        // 🔥 OUT OF STOCK = HARD LOCK UI
        // ===============================
        if (stock <= 0) {
            // HARD hide
            addBtn && (addBtn.style.display = "none");
            qtyGroup && (qtyGroup.style.display = "none");

            // Remove any +/- leftovers
            wrapper.querySelectorAll(".pdp-plus, .pdp-minus").forEach(b => {
                b.disabled = true;
            });

            // Remove existing message first
            wrapper.querySelector(".pdp-out-of-stock")?.remove();

            // Add styled OOS
            const msg = document.createElement("div");
            msg.className = "pdp-out-of-stock";
            msg.innerText = "Out of Stock";
            wrapper.appendChild(msg);

            return; // 🔴 DO NOT run cart logic
        }

        // ===============================
        // NORMAL CART LOGIC (ONLY IF IN STOCK)
        // ===============================
        addBtn && (addBtn.style.display = "");
        qtyGroup && (qtyGroup.style.display = "");

        wrapper.querySelector(".pdp-out-of-stock")?.remove();

        const productId = String(wrapper.dataset.productId);
        const variantId = String(wrapper.dataset.variantId || "");
        const qty = getCartQty(productId, variantId);

        if (qty > 0) {
            addBtn?.classList.add("hidden");
            qtyGroup?.classList.remove("hidden");
        } else {
            addBtn?.classList.remove("hidden");
            qtyGroup?.classList.add("hidden");
        }
    });
}

function renderCartButton(wrapper) {

    // ✅ DO NOT override PDP (sticky + desktop)
    if (
        wrapper.classList.contains("pdp-cart-btn") ||
        wrapper.classList.contains("pdp-cart-btn-desktop")
    ) {
        return;
    }

    // 🔴 GLOBAL STOCK GUARD (THIS WAS MISSING)
    if (
        wrapper.dataset.stock !== undefined &&
        Number(wrapper.dataset.stock) <= 0
    ) {
        wrapper.innerHTML = `
            <div class="out-of-stock-btn">Out of Stock</div>
        `;
        return;
    }


    const productId  = String(wrapper.dataset.productId);
    const name       = wrapper.dataset.name;
    const price      = Number(wrapper.dataset.price);
    const finalPrice = Number(wrapper.dataset.finalPrice || price);
    const image      = wrapper.dataset.image;

    const variantId   = String(wrapper.dataset.variantId || "");
    const baseSelected = wrapper.dataset.baseSelected === "1";

    let hasRealVariants = false;
    let variantsArr = [];

    try {
        variantsArr = JSON.parse(wrapper.dataset.variants || "[]");

        // 🔑 REAL VARIANTS = NOT BASE
        hasRealVariants = variantsArr.some(v =>
            v.id && !String(v.id).startsWith("BASE-")
        );
    } catch (e) {
        hasRealVariants = false;
    }

    // ===============================
    // AUTO BASE MODE (NO REAL VARIANTS)
    // ===============================
    if (!hasRealVariants) {
        wrapper.dataset.variantId = "";
        wrapper.dataset.variantPrice = "";
        wrapper.dataset.variantLabel = "";
    }

    // 🔑 Variant-aware qty lookup
    const qty = getCartQty(productId, variantId);

    // 🔑 STOP CLICK FROM BUBBLING TO CARD
    wrapper.onclick = (e) => e.stopPropagation();

    // ===============================
    // QTY = 0 → SHOW ADD
    // ===============================
    if (qty === 0) {
        const btn = document.createElement("button");
        btn.className = "add-btn";
        btn.innerText = "Add";

        btn.onclick = (e) => {
            e.stopPropagation();

            // 🔥 LISTING + VARIANTS → OPEN POPUP
            if (hasRealVariants && !variantId && !baseSelected) {
                // ✅ CRITICAL: remember which product opened the popup
                activeListingWrapper = wrapper;
                openListingVariantPopup(wrapper);
                return;
            }

            // ✅ NORMAL ADD FLOW
            if (variantId) {
                addToCartVariant(
                    productId,
                    name,
                    price,
                    finalPrice,
                    image,
                    variantId,
                    finalPrice,
                    wrapper.dataset.variantLabel || ""
                );
            } else {
                addToCart(productId, name, price, finalPrice, image);
            }
        };

        wrapper.innerHTML = "";
        wrapper.appendChild(btn);
        return;
    }

    // ===============================
    // QTY > 0 → SHOW +/- GROUP
    // ===============================
    const group = document.createElement("div");
    group.className = "qty-btn-group";

    const minus = document.createElement("button");
    minus.innerText = "−";
    minus.onclick = (e) => {
        e.stopPropagation();
        updateQty(productId, variantId, -1);
    };

    const count = document.createElement("span");
    count.className = "qty";
    count.innerText = qty;

    const plus = document.createElement("button");
    plus.innerText = "+";
    plus.onclick = (e) => {
        e.stopPropagation();

        // 🔥 LISTING + VARIANTS → OPEN POPUP
        if (hasRealVariants && !variantId && !baseSelected) {
            // ✅ CRITICAL: remember which product opened the popup
            activeListingWrapper = wrapper;
            openListingVariantPopup(wrapper);
            return;
        }

        updateQty(productId, variantId, 1);
    };

    group.append(minus, count, plus);
    wrapper.innerHTML = "";
    wrapper.appendChild(group);
}


function changeQty(productId, delta) {
    const cartKey = getCartKey();
    let cart = JSON.parse(localStorage.getItem(cartKey) || "[]");

    const item = cart.find(i => i.id === productId);
    if (!item) return;

    item.qty += delta;

    if (item.qty <= 0) {
        cart = cart.filter(i => i.id !== productId);
    }

    localStorage.setItem(cartKey, JSON.stringify(cart));

    // ✅ clear base intent after add
wrapper?.dataset && (wrapper.dataset.baseSelected = "");

    refreshAllCartButtons();

    if (typeof loadCart === "function") loadCart();
    if (typeof updateMiniCartFromStorage === "function") {
        updateMiniCartFromStorage();
    }
}


function refreshAllCartButtons() {
    document
        .querySelectorAll(".cart-btn-wrapper")
        .forEach(renderCartButton);

    renderPdpCartButton();
    updatePdpCartIcon();

    // 🔥 ADD THIS LINE
    if (typeof updateMiniCartFromStorage === "function") {
        updateMiniCartFromStorage();
    }
}



function updatePdpCartIcon() {
    if (!document.body.classList.contains("pdp-page")) return;

    const icon = document.getElementById("pdpCartIcon");
    const badge = document.getElementById("pdpCartBadge");

    if (!icon || !badge) return;

    const cart = JSON.parse(localStorage.getItem(getCartKey()) || "[]");

    let totalQty = 0;
    cart.forEach(item => {
        totalQty += item.qty;
    });

    if (totalQty > 0) {
        icon.classList.remove("hidden");
        badge.classList.remove("hidden");
        badge.innerText = totalQty;
    } else {
        icon.classList.add("hidden");
        badge.classList.add("hidden");
    }
}




let searchTimeout = null;

function searchProducts(query) {
    query = query.trim();

    const hero = document.getElementById("heroSection");
    const recommended = document.getElementById("recommendedSection");
    const products = document.getElementById("productsSection");
    const categoryTree = document.getElementById("categoryTreeSection");

    const festivalSection = document.getElementById("festivalResultsSection");
    const bigSaleSection = document.getElementById("bigSaleSection"); // ✅ ADD
    const searchSection = document.getElementById("searchResultsSection");
    const searchResults = document.getElementById("search-results");
    const offerFilterSection = document.getElementById("offerFilterSection"); // ✅ ADD


    /* ===============================
       EMPTY SEARCH → RESTORE VIEW
    =============================== */
    if (!query) {
        hero?.classList.remove("hidden");
        recommended?.classList.remove("hidden");
        products?.classList.remove("hidden");
        categoryTree?.classList.remove("hidden");

        festivalSection?.classList.add("hidden");
        bigSaleSection?.classList.remove("hidden"); // ✅ RESTORE
        offerFilterSection?.classList.remove("hidden"); // ✅ RESTORE TOP OFFERS

        searchSection?.classList.add("hidden");
        searchResults.innerHTML = "";
        return;
    }

    clearTimeout(searchTimeout);
    searchTimeout = setTimeout(() => {

        const storeId = localStorage.getItem("qcom_store_id");
        if (!storeId) return;

        fetch(`/qcom/api/products/search?q=${encodeURIComponent(query)}&store_id=${storeId}`)
            .then(res => res.json())
            .then(data => {

                /* 🔑 SEARCH OVERRIDES EVERYTHING */
                hero?.classList.add("hidden");
                recommended?.classList.add("hidden");
                products?.classList.add("hidden");
                categoryTree?.classList.add("hidden");
                festivalSection?.classList.add("hidden");
                bigSaleSection?.classList.add("hidden"); // ✅ HIDE
                offerFilterSection?.classList.add("hidden"); // ✅ HIDE TOP OFFERS

                searchSection.classList.remove("hidden");
                searchResults.className = "product-grid";

                if (!data || data.length === 0) {
                    searchResults.innerHTML = `
                        <p style="padding:12px;color:#64748b">
                            No products found for "${query}"
                        </p>
                    `;
                    return;
                }

                searchResults.innerHTML = data.map(renderProductCard).join("");
                refreshAllCartButtons();
            })
            .catch(err => {
                console.error("Search error:", err);
            });

    }, 300);
}




function renderProductCard(p) {
    const originalPrice = p.original_price ?? p.price;
    const finalPrice = p.final_price ?? originalPrice;
    const hasOffer = p.offer_active === "Y" && finalPrice < originalPrice;

    const imgUrl = p.image
        ? `/static/uploads/products/${p.image}`
        : `/static/qcom/no-image.webp`;

    const hasVariants = p.variants && p.variants.length > 0;

    return `
        <div class="product-card">

            ${hasOffer ? `
                <div class="offer-badge">
                    ${p.offer_type === "PERCENT"
                        ? `${p.offer_value}% OFF`
                        : `₹${p.offer_value} OFF`}
                </div>
            ` : ""}

            <!-- 👇 CLICKABLE AREA ONLY -->
            <div class="product-click"
                 onclick="window.location.href='/qcom/product/${p.id}'">

                <img src="${imgUrl}" alt="${p.name}">
                <h4>${p.name}</h4>

            </div>

            <p>
                ${hasOffer ? `
                    <span class="old-price">₹${originalPrice}</span>
                    <span class="final-price">₹${finalPrice}</span>
                ` : `
                    <span class="final-price">₹${originalPrice}</span>
                `}
            </p>

            ${p.stock_qty > 0 ? `
                <div class="cart-btn-wrapper listing-cart-btn"
                     onclick="event.stopPropagation()"

                     data-product-id="${p.id}"
                     data-name="${p.name.replace(/"/g, "&quot;")}"
                     data-price="${originalPrice}"
                     data-final-price="${finalPrice}"
                     data-image="${imgUrl}"

                     data-has-variants="${hasVariants ? "1" : "0"}"
                     data-variants='${JSON.stringify(p.variants || [])}'>
                </div>
            ` : `
                <span class="out-of-stock">Out of stock</span>
            `}
        </div>
    `;
}







document.addEventListener("DOMContentLoaded", loadBigSaleProducts);

function loadBigSaleProducts() {
    fetch("/qcom/api/top-offers")
        .then(res => res.json())
        .then(renderBigSaleProducts)
        .catch(err => console.error("Big sale products error:", err));
}

function renderBigSaleProducts(products) {
    const grid = document.getElementById("bigSaleGrid");
    if (!products || !products.length) return;

    grid.innerHTML = products.map(p => `
        <a href="/qcom/product/${p.id}" class="big-sale-product">
            <span class="big-sale-discount">
                UP TO ${Math.round(p.offer_pct)}% OFF
            </span>

            <img src="/static/uploads/products/${p.image}" alt="${p.name}">

            <div class="big-sale-name">${p.name}</div>

            <div class="big-sale-prices">
                <span class="big-sale-final">₹${p.final_price}</span>
                <span class="big-sale-original">₹${p.price}</span>
            </div>
        </a>
    `).join("");
}




function loadOfferFilters() {
    fetch("/qcom/api/offer-filters")
        .then(res => res.json())
        .then(discounts => {
            const container = document.getElementById("offer-filter-list");
            if (!container || !discounts.length) return;

            container.innerHTML = "";

            discounts.forEach(value => {
                const div = document.createElement("div");
                div.className = "offer-circle";

                div.innerHTML = `
                    ${value}%<span>OFF</span>
                `;

                div.onclick = () => {
    window.location.href = `/qcom/offers?discount=${value}`;
};

                container.appendChild(div);
            });
        })
        .catch(err => console.error("Offer filter error:", err));
}



function updateQty(productId, variantId, delta) {
    const cartKey = getCartKey();
    let cart = JSON.parse(localStorage.getItem(cartKey) || "[]");

    const pid = String(productId);
    const vid = String(variantId || "");

    const item = cart.find(i =>
        String(i.id) === pid &&
        String(i.variant_id || "") === vid
    );

    if (!item) {
        console.warn("Cart item not found for:", pid, vid, cart);
        return;
    }

    item.qty += delta;

    if (item.qty <= 0) {
        cart = cart.filter(i =>
            !(
                String(i.id) === pid &&
                String(i.variant_id || "") === vid
            )
        );
    }

    localStorage.setItem(cartKey, JSON.stringify(cart));

    // 🔑 FULL UI SYNC
    if (typeof loadCart === "function") loadCart();
    if (typeof updateMiniCartFromStorage === "function") {
        updateMiniCartFromStorage();
    }
    refreshAllCartButtons();
}

let activeListingWrapper = null;
let pendingPdpAction = null; // "add" or "plus"

function openVariantPopup(actionType) {
    pendingPdpAction = actionType;

    const popup = document.getElementById("variantPopup");
    if (!popup) return;

    // Reset selection
    document
        .querySelectorAll(".variant-radio-card")
        .forEach(c => c.classList.remove("selected"));

    document
        .querySelectorAll(".variant-radio-card input")
        .forEach(i => i.checked = false);

    popup.classList.remove("hidden");

    // 🔑 Prevent background scroll
    document.body.style.overflow = "hidden";

    bindVariantRadioCards();
}

function closeVariantPopup() {
    const popup = document.getElementById("variantPopup");
    if (popup) popup.classList.add("hidden");

    // 🔑 Restore scroll
    document.body.style.overflow = "";
}

document.addEventListener("DOMContentLoaded", function () {
    const cancelBtn = document.getElementById("variantPopupCancel");
    const confirmBtn = document.getElementById("variantPopupConfirm");

    if (cancelBtn) {
        cancelBtn.onclick = closeVariantPopup;
    }

    if (confirmBtn) {
        confirmBtn.onclick = () => {

    // 🔑 Get selected radio card
    const selectedCard = document.querySelector(".variant-radio-card.selected");

    if (!selectedCard) {
        alert("Please select an option");
        return;
    }

    // Extract data
    const variantId = selectedCard.dataset.variantId;
    const price = selectedCard.dataset.price;
    const label = selectedCard.dataset.label;

    // -----------------------------
    // PDP OR LISTING TARGET
    // -----------------------------
    let targetWrapper = document.querySelector(".pdp-cart-btn");

    if (activeListingWrapper) {
        targetWrapper = activeListingWrapper;
    }

    if (!targetWrapper) return;

    // ==========================
    // ✅ BASE PRODUCT SELECTED
    // ==========================
    if (variantId && variantId.startsWith("BASE-")) {

        // Clear variant data (treat as base)
        targetWrapper.dataset.variantId = "";
        targetWrapper.dataset.variantPrice = "";
        targetWrapper.dataset.variantLabel = "";

         // ✅ NEW: explicit base intent
    targetWrapper.dataset.baseSelected = "1";

        closeVariantPopup();

        // 🔑 AUTO ADD BASE PRODUCT
        if (targetWrapper.classList.contains("pdp-cart-btn")) {

            if (pendingPdpAction === "add") {
                targetWrapper.querySelector(".pdp-add-btn")?.click();
            }

            if (pendingPdpAction === "plus") {
                targetWrapper.querySelector(".pdp-plus")?.click();
            }

        } else {
            // LISTING
            // ==========================
// LISTING: DIRECT ADD (NO CLICK)
// ==========================
if (variantId && !variantId.startsWith("BASE-")) {
    addToCartVariant(
        targetWrapper.dataset.productId,
        targetWrapper.dataset.name,
        targetWrapper.dataset.price,
        price,
        targetWrapper.dataset.image,
        variantId,
        price,
        label
    );
} else {
    addToCart(
        targetWrapper.dataset.productId,
        targetWrapper.dataset.name,
        targetWrapper.dataset.price,
        targetWrapper.dataset.finalPrice,
        targetWrapper.dataset.image
    );
}

refreshAllCartButtons();

        }

    }
    // ==========================
    // ✅ REAL VARIANT SELECTED
    // ==========================
    else {

        // Apply variant to target wrapper
        targetWrapper.dataset.variantId = variantId;
        targetWrapper.dataset.variantPrice = price;
        targetWrapper.dataset.finalPrice = price;
        targetWrapper.dataset.variantLabel = label;

        // ✅ clear base intent
targetWrapper.dataset.baseSelected = "";

        closeVariantPopup();
        refreshAllCartButtons();

        // -----------------------------
        // AUTO ADD / PLUS
        // -----------------------------
        if (targetWrapper.classList.contains("pdp-cart-btn")) {

            // PDP flow
            if (pendingPdpAction === "add") {
                targetWrapper.querySelector(".pdp-add-btn")?.click();
            }

            if (pendingPdpAction === "plus") {
                targetWrapper.querySelector(".pdp-plus")?.click();
            }

        } else {
            // LISTING flow → always add once
            targetWrapper.querySelector(".add-btn")?.click();
        }
    }

    // 🔑 CRITICAL CLEANUP
    activeListingWrapper = null;
    pendingPdpAction = null;
};

    }
});


function bindVariantRadioCards() {
    const cards = document.querySelectorAll(".variant-radio-card");

    cards.forEach(card => {
        card.onclick = () => {
            cards.forEach(c => c.classList.remove("selected"));
            card.classList.add("selected");

            const input = card.querySelector("input[type=radio]");
            if (input) input.checked = true;
        };
    });
}


function openListingVariantPopup(wrapper) {
    const popup = document.getElementById("variantPopup");
    const list = document.getElementById("variantRadioList");

    if (!popup || !list) return;

    list.innerHTML = "";

    const variants = JSON.parse(wrapper.dataset.variants || "[]");

    variants.forEach(v => {
        const label = document.createElement("label");
        label.className = "variant-radio-card";
        label.dataset.variantId = v.id;
        label.dataset.price = v.price;
        label.dataset.stock = v.stock_qty;
        label.dataset.label = `${v.label} — ₹${v.price}`;

        label.innerHTML = `
            <input type="radio" name="variantRadio" value="${v.id}">
            <div class="variant-radio-main">
                <div class="variant-radio-label">${v.label}</div>
                <div class="variant-radio-price">₹${v.price}</div>
            </div>
            <div class="variant-radio-stock ${v.stock_qty > 0 ? "in-stock" : "out-stock"}">
                ${v.stock_qty > 0 ? "In Stock" : "Out of Stock"}
            </div>
        `;

        list.appendChild(label);
    });

    popup.classList.remove("hidden");
    document.body.style.overflow = "hidden";

    bindVariantRadioCards();
}



/* ================= HERO BASE JS (STRUCTURE ONLY) ================= */

function renderThemeCTA({ title, subtitle, buttonText, buttonUrl }) {
    const mount = document.getElementById("heroThemeCTA");
    if (!mount) return;

    mount.innerHTML = `
        <div class="theme-cta">
            <div>
                <strong>${title}</strong>
                <span>${subtitle}</span>
            </div>
            <button class="theme-cta-btn">${buttonText}</button>
        </div>
    `;

    const btn = mount.querySelector(".theme-cta-btn");
    if (btn && buttonUrl) {
        btn.addEventListener("click", function () {
            window.location.href = buttonUrl;
        });
    }
}


