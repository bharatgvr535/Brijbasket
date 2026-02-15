/* ======================================================
   CART UTILITIES
====================================================== */

function normalizeCartIds(cart) {
    cart.forEach(item => {
        item.id = Number(item.id);
        if (item.variant_id !== undefined && item.variant_id !== null) {
            item.variant_id = Number(item.variant_id);
        }
    });
}


function getCartKey() {
    const user = localStorage.getItem("qcom_user_id");
    return user ? `qcom_cart_user_${user}` : "qcom_cart_guest";
}

/* ======================================================
   LOAD CART
====================================================== */

function loadCart() {
    const cartKey = getCartKey();
    let cart = JSON.parse(localStorage.getItem(cartKey) || "[]");
    normalizeCartIds(cart);

    const itemsDiv = document.getElementById("cart-items");
    const totalDiv = document.getElementById("cart-total");
    const checkoutBtn = document.querySelector(".checkout-wrapper button");

    itemsDiv.innerHTML = "";
    totalDiv.innerHTML = "";

    if (!cart.length) {
        itemsDiv.innerHTML = "<p>Your cart is empty</p>";
        localStorage.removeItem("qcom_bill");
        localStorage.removeItem("qcom_cart_blocked");

        if (checkoutBtn) {
            checkoutBtn.disabled = false;
            checkoutBtn.innerText = "Proceed to Checkout";
        }

        if (typeof updateMiniCartFromStorage === "function") {
            updateMiniCartFromStorage();
        }
        return;
    }

    const healed = normalizeCart(cart);
    if (healed) {
        localStorage.setItem(cartKey, JSON.stringify(cart));
    }

    let itemsTotal = 0;
    let hasOutOfStock = false;

    cart.forEach(item => {
        const unitPrice = item.final_price;
        const lineTotal = item.qty * unitPrice;

        if (!item._out_of_stock) {
            itemsTotal += lineTotal;
        } else {
            hasOutOfStock = true;
        }

        let imageUrl = "/static/images/no-image.png";
        if (item.image) {
            imageUrl = item.image.toString().trim().replace(/^['"]+|['"]+$/g, "");
            if (!imageUrl.startsWith("/")) imageUrl = "/" + imageUrl;
        }

        const div = document.createElement("div");
        div.className = "cart-item";

        if (item._out_of_stock === true) {
            div.classList.add("out-of-stock");
        }

        const productUrl = `/qcom/product/${item.id}`;

        div.innerHTML = `
            <!-- CLICKABLE PRODUCT IMAGE -->
            <a href="${productUrl}" class="cart-product-link">
                <img src="${imageUrl}" class="cart-item-image">
            </a>

            <div class="cart-item-info">
                <strong>
                    <a href="${productUrl}" class="cart-product-name">
                        ${item.name}
                    </a>
                    ${item.variant_label ? `<small>(${item.variant_label})</small>` : ""}
                </strong>

                ${
                    item._out_of_stock
                        ? `<div class="out-of-stock-msg">
                              This item is out of stock. Remove it or replace with a similar product.
                           </div>`
                        : ""
                }

                <br>
                ${
                    item.price !== item.final_price
                        ? `<span class="price-old">₹${item.price}</span>
                           <span class="price-final">₹${item.final_price}</span>`
                        : `<span class="price-final">₹${item.price}</span>`
                }
            </div>

            <div class="cart-actions">
    <div class="qty-controls ${item._out_of_stock ? "qty-out-of-stock" : ""}">
    <button
        class="qty-btn minus-btn ${item._out_of_stock ? "highlight-remove" : ""}"
        onclick="updateQty(${item.id}, '${item.variant_id || ""}', -1)">
        −
    </button>

    <span>${item.qty}</span>

    <button
        class="qty-btn plus-btn"
        ${item._out_of_stock ? "disabled" : ""}
        onclick="updateQty(${item.id}, '${item.variant_id || ""}', 1)">
        +
    </button>
</div>

</div>


            <div class="cart-line-total">
                ₹${lineTotal.toFixed(2)}
            </div>
        `;

        itemsDiv.appendChild(div);
    });

    // ----------------------------
    // Billing (valid items only)
    // ----------------------------
    const GST_RATE = 0.18;
    const DELIVERY_CHARGE = 30;

    const gstAmount = itemsTotal * GST_RATE;
    const grandTotal = itemsTotal + gstAmount + DELIVERY_CHARGE;

    localStorage.setItem("qcom_bill", JSON.stringify({
        items_total: itemsTotal,
        gst: gstAmount,
        delivery: DELIVERY_CHARGE,
        grand_total: grandTotal
    }));

    totalDiv.innerHTML = `
        <div class="cart-total-box">
            <div class="cart-total-row">
                <span>Items Total</span>
                <span>₹${itemsTotal.toFixed(2)}</span>
            </div>
            <div class="cart-total-row">
                <span>GST (18%)</span>
                <span>₹${gstAmount.toFixed(2)}</span>
            </div>
            <div class="cart-total-row">
                <span>Delivery Charges</span>
                <span>₹${DELIVERY_CHARGE.toFixed(2)}</span>
            </div>
            <div class="cart-total-divider"></div>
            <div class="cart-total-row cart-grand-total">
                <span>Grand Total</span>
                <span>₹${grandTotal.toFixed(2)}</span>
            </div>
        </div>
    `;

    if (checkoutBtn) {
        checkoutBtn.disabled = false;
        checkoutBtn.innerText = "Proceed to Checkout";
    }

    const cartBlocked = localStorage.getItem("qcom_cart_blocked") === "1";

    if (cartBlocked && hasOutOfStock && checkoutBtn) {
        checkoutBtn.disabled = true;
        checkoutBtn.innerText = "Remove out of stock items";
    }

    if (!hasOutOfStock) {
        localStorage.removeItem("qcom_cart_blocked");
    }

    if (typeof updateMiniCartFromStorage === "function") {
        updateMiniCartFromStorage();
    }
}








/* ======================================================
   CART RECOMMENDATIONS (UPDATED)
====================================================== */

function loadCartRecommendations() {
    const cart = JSON.parse(localStorage.getItem(getCartKey()) || "[]");
    if (!cart.length) return;

    const storeId = localStorage.getItem("qcom_store_id");
    const productIds = cart.map(i => i.id);

    fetch(`/qcom/api/cart-recommended/${storeId}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ product_ids: productIds })
    })
        .then(res => res.json())
        .then(renderCartRecommendations)
        .catch(err => console.error("Cart recommendations error", err));
}

function renderCartRecommendations(products) {
    const container = document.getElementById("cart-recommendations");
    if (!container) return;

    container.innerHTML = "";

    if (!products || !products.length) {
        container.innerHTML =
            "<p style='font-size:13px;color:#64748b'>No suggestions available</p>";
        return;
    }

    products.forEach(p => {
        const imgUrl = p.image
            ? `/static/uploads/products/${p.image}`
            : `/static/qcom/no-image.webp`;

        const hasOffer = p.offer_active === "Y" && p.final_price < p.price;

        const priceHtml = hasOffer
            ? `
                <div class="cart-rec-price-wrap">
                    <span class="price-original">₹${p.price}</span>
                    <span class="price-final">₹${p.final_price}</span>
                </div>
              `
            : `
                <div class="cart-rec-price-wrap">
                    <span class="price-final">₹${p.price}</span>
                </div>
              `;

        const offerBadge = hasOffer
            ? `
                <div class="offer-badge">
                    ${p.offer_type === "PERCENT"
                        ? `${p.offer_value}% OFF`
                        : `₹${p.offer_value} OFF`}
                </div>
              `
            : "";

        container.innerHTML += `
            <div class="cart-rec-card">
                <div class="cart-rec-image-wrap">
                    ${offerBadge}
                    <a href="/qcom/product/${p.id}">
                        <img src="${imgUrl}">
                    </a>
                </div>

                <div class="cart-rec-name">${p.name}</div>

                ${priceHtml}

                <div class="cart-btn-wrapper"
                    data-product-id="${p.id}"
                    data-name="${p.name.replace(/"/g, "&quot;")}"
                    data-price="${p.price}"
                    data-final-price="${p.final_price ?? p.price}"
                    data-image="${imgUrl}">
                </div>
            </div>
        `;
    });

    /* 🔑 IMPORTANT */
    refreshAllCartButtons();
}

/* ======================================================
   CHECKOUT
====================================================== */

function goCheckout() {
    const paymentMethod =
        document.querySelector("input[name='payment']:checked")?.value;

    if (!paymentMethod) {
        alert("Please select a payment method");
        return;
    }

    localStorage.setItem("qcom_payment_method", paymentMethod);

    const cartKey = getCartKey();
    const cart = JSON.parse(localStorage.getItem(cartKey) || "[]");
    normalizeCartIds(cart);

    fetch("/qcom/check-login")
        .then(res => res.json())
        .then(data => {
            if (!data.logged_in) {
                openLoginModal();
                return;
            }

            // 🔥 VALIDATE STOCK BEFORE CHECKOUT
            fetch("/qcom/validate-cart-stock", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ cart })
            })
            .then(res => {
                if (res.status === 409) {
                    return res.json().then(data => {
                        throw data;
                    });
                }
                return res.json();
            })
            .then(() => {
                // ✅ All stock OK
                window.location.href = "/qcom/checkout";
            })
            .catch(err => {
                // ❌ Stock issue
                if (err && err.issues) {
                    handleOutOfStockItems(err.issues);
                } else {
                    alert("Unable to validate cart stock. Please try again.");
                }
            });
        });
}


function handleOutOfStockItems(issues) {
    const cartKey = getCartKey();
    let cart = JSON.parse(localStorage.getItem(cartKey) || "[]");
    normalizeCartIds(cart);

    let blocked = false;

    cart.forEach(item => {
        const match = issues.find(i => {
    if (Number(i.id) !== Number(item.id)) return false;

    if (i.variant_id != null) {
        return Number(i.variant_id) === Number(item.variant_id);
    }

    return true;
});


  if (match) {
    item._out_of_stock = true;
    item._blocked_reason = "OUT_OF_STOCK";
}


    });

    localStorage.setItem(cartKey, JSON.stringify(cart));

    // 🔥 mark that checkout was attempted and blocked
    localStorage.setItem("qcom_cart_blocked", "1");

    // Re-render cart (fade items, show badge)
    loadCart();

    // 🔥 NOW disable checkout (only after click)
    const btn = document.querySelector(".checkout-wrapper button");
    if (btn) {
        btn.disabled = true;
        btn.innerText = "Remove out of stock items";
    }

    alert(
        "Some items in your cart are out of stock.\n" +
        "Please remove them or replace with similar products to proceed."
    );
}

function disableCheckoutButton() {
    const btn = document.querySelector(".checkout-action-bar button");
    if (btn) {
        btn.disabled = true;
        btn.innerText = "Remove out of stock items";
    }
}



/* ======================================================
   CART SELF-HEAL
====================================================== */

function normalizeCart(cart) {
    let updated = false;
    cart.forEach(item => {
        if (item.final_price === undefined || item.final_price === null) {
            item.final_price = item.price;
            updated = true;
        }
    });
    return updated;
}



/* ======================================================
   CART OFFER FILTERS (CIRCLES ONLY)
====================================================== */

function loadCartOfferFilters() {
    fetch("/qcom/api/offer-filters")
        .then(res => res.json())
        .then(discounts => {
            const container =
                document.getElementById("cart-offer-filters");

            if (!container || !discounts.length) return;

            container.innerHTML = "";

            discounts.forEach(value => {
                const div = document.createElement("div");
                div.className = "cart-offer-circle";
                div.innerHTML = `
                    ${value}%<span>OFF</span>
                `;

                div.onclick = () => {
                    window.location.href =
                        `/qcom/offers?discount=${value}`;
                };

                container.appendChild(div);
            });
        })
        .catch(err =>
            console.error("Cart offer filters error", err)
        );
}


function revalidateCartStockOnLoad() {
    const cartKey = getCartKey();
    let cart = JSON.parse(localStorage.getItem(cartKey) || "[]");

    if (!cart.length) return;

    // Normalize IDs (important)
    cart.forEach(i => i.id = Number(i.id));

    fetch("/qcom/validate-cart-stock", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ cart })
    })
    .then(res => {
        if (res.status === 409) {
            return res.json();
        }
        return { status: "ok", issues: [] };
    })
    .then(data => {
        let hasIssues = false;

        cart.forEach(item => {
            const issue = data.issues?.find(i => Number(i.id) === item.id);

            if (issue) {
                item._out_of_stock = true;
                hasIssues = true;
            } else {
                // ✅ CLEAR stale state
                delete item._out_of_stock;
                delete item._blocked_reason;
            }
        });

        localStorage.setItem(cartKey, JSON.stringify(cart));

        if (!hasIssues) {
            localStorage.removeItem("qcom_cart_blocked");
        }

        loadCart();
    })
    .catch(() => {
        // Silent fail – do NOT block UI on load
        console.warn("Cart stock revalidation failed");
    });
}
