function renderBillSummary() {
    const bill = JSON.parse(localStorage.getItem("qcom_bill"));

    if (!bill) {
        alert("Billing information missing. Please review cart.");
        window.location.href = "/qcom/cart";
        return;
    }

    document.getElementById("bill-summary").innerHTML = `
    <h3>Bill Details</h3>

    <div class="bill-box">
        <div class="bill-row">
            <span>Items Total</span>
            <span>₹${bill.items_total.toFixed(2)}</span>
        </div>

        <div class="bill-row">
            <span>GST</span>
            <span>₹${bill.gst.toFixed(2)}</span>
        </div>

        <div class="bill-row">
            <span>Delivery Charges</span>
            <span>₹${bill.delivery.toFixed(2)}</span>
        </div>

        <div class="bill-divider"></div>

        <div class="bill-row bill-grand">
            <span>Grand Total</span>
            <span>₹${bill.grand_total.toFixed(2)}</span>
        </div>
    </div>
`;

}



function showProcessing() {
    const overlay = document.getElementById("processing-overlay");
    if (overlay) overlay.style.display = "flex";
}

function hideProcessing() {
    const overlay = document.getElementById("processing-overlay");
    if (overlay) overlay.style.display = "none";
}

function submitCheckout() {
    console.log("submitCheckout called");

    const btn = document.querySelector(".checkout-action-bar button");

    // 🔥 Show processing immediately
    showProcessing();

    if (btn) {
        btn.disabled = true;
        btn.innerText = "Processing...";
    }

    const cartKey = getCartKey();
    const cart = JSON.parse(localStorage.getItem(cartKey) || "[]");

    const storeId = localStorage.getItem("qcom_store_id");
    const bill = JSON.parse(localStorage.getItem("qcom_bill"));
    const paymentMethod = localStorage.getItem("qcom_payment_method");

    if (!cart.length) {
        alert("Your cart is empty");
        hideProcessing();
        if (btn) { btn.disabled = false; btn.innerText = "Place Order"; }
        return;
    }

    if (!storeId) {
        alert("Store not selected");
        hideProcessing();
        if (btn) { btn.disabled = false; btn.innerText = "Place Order"; }
        return;
    }

    if (!bill) {
        alert("Billing information missing. Please review cart.");
        hideProcessing();
        if (btn) { btn.disabled = false; btn.innerText = "Place Order"; }
        return;
    }

    if (!paymentMethod) {
        alert("Please select a payment method");
        hideProcessing();
        if (btn) { btn.disabled = false; btn.innerText = "Place Order"; }
        return;
    }

    const selectedAddress = document.querySelector(
        'input[name="delivery_address"]:checked'
    );

    if (!selectedAddress) {
        alert("Please select a delivery address");
        hideProcessing();
        if (btn) { btn.disabled = false; btn.innerText = "Place Order"; }
        return;
    }

    const addressId = selectedAddress.value;

    const payload = {
        store_id: storeId,
        address_id: addressId,
        cart: cart,
        items_total: bill.items_total,
        gst: bill.gst,
        delivery_charge: bill.delivery,
        grand_total: bill.grand_total,
        payment_method: paymentMethod
    };

    /* ==========================
       CASH ON DELIVERY
       ========================== */
    if (paymentMethod === "COD") {
        fetch("/qcom/verify_payment", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                ...payload,
                payment_id: "COD"
            })
        })
        .then(res => res.json())
        .then(data => {
            if (data.status === "success") {
                localStorage.removeItem(cartKey);
                localStorage.removeItem("qcom_bill");

                window.location.href =
                    "/qcom/order-success?order=" + data.order_no;
            } else {
                hideProcessing();
                alert(data.message || "Order failed");
                if (btn) { btn.disabled = false; btn.innerText = "Place Order"; }
            }
        })
        .catch(err => {
            console.error("COD error:", err);
            hideProcessing();
            alert("Order processing failed");
            if (btn) { btn.disabled = false; btn.innerText = "Place Order"; }
        });

        return;
    }

    /* ==========================
       RAZORPAY (REDIS PENDING FLOW)
       ========================== */
    if (paymentMethod === "RAZORPAY") {

        fetch("/qcom/create-razorpay-order", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                ...payload,
                amount: Math.round(bill.grand_total * 100)
            })
        })
        .then(res => res.json())
        .then(order => {

            if (!order.razorpay_order_id || !order.pending_key) {
                hideProcessing();
                alert("Failed to initiate payment");
                if (btn) { btn.disabled = false; btn.innerText = "Place Order"; }
                return;
            }

            console.log("AndroidPay object:", window.AndroidPay);

            // ================= ANDROID APP =================
            if (window.AndroidPay) {

                console.log("Calling native AndroidPay.startNativePayment");

                // Keep overlay ON for native app handoff
                AndroidPay.startNativePayment(
                    order.razorpay_order_id,
                    order.amount,
                    order.pending_key,
                    order.attempt_id
                );

                return; // STOP here for Android app
            }

            // ================= WEB BROWSER =================
            console.log("Falling back to web Razorpay");

            const options = {
                key: order.key,
                amount: order.amount,
                currency: "INR",
                name: "Quick Commerce",
                description: "Order Payment",
                order_id: order.razorpay_order_id,

                handler: function (response) {
                    // Keep overlay ON during verification
                    fetch("/qcom/verify-razorpay-payment", {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({
                            razorpay_payment_id: response.razorpay_payment_id,
                            razorpay_order_id: response.razorpay_order_id,
                            razorpay_signature: response.razorpay_signature,
                            pending_key: order.pending_key,
                            attempt_id: order.attempt_id 
                        })
                    })
                    .then(res => res.json())
                    .then(data => {
                        if (data.status === "success") {
                            localStorage.removeItem(cartKey);
                            localStorage.removeItem("qcom_bill");

                            window.location.href =
                                "/qcom/order-success?order=" + data.order_no;
                        } else {
                            hideProcessing();
                            alert(data.message || "Payment verification failed");
                            if (btn) { btn.disabled = false; btn.innerText = "Place Order"; }
                        }
                    })
                    .catch(err => {
                        console.error("Verify payment error:", err);
                        hideProcessing();
                        alert("Payment verification failed");
                        if (btn) { btn.disabled = false; btn.innerText = "Place Order"; }
                    });
                },

                modal: {
                    ondismiss: function () {
                        // User closed Razorpay popup
                        hideProcessing();
                        if (btn) { btn.disabled = false; btn.innerText = "Place Order"; }
                    }
                }
            };

            // Hide overlay right before popup
            hideProcessing();

            new Razorpay(options).open();
        })
        .catch(err => {
            console.error("Razorpay init error:", err);
            hideProcessing();
            alert("Failed to start payment");
            if (btn) { btn.disabled = false; btn.innerText = "Place Order"; }
        });

        return;
    }
}


// ================= ANDROID NATIVE PAYMENT CALLBACK =================

window.onAndroidPaymentSuccess = function(orderNo) {

    console.log("Android payment success:", orderNo);

    const cartKey = getCartKey();
    localStorage.removeItem(cartKey);
    localStorage.removeItem("qcom_bill");

    window.location.href = "/qcom/order-success?order=" + orderNo;
};

window.onAndroidPaymentFailed = function() {
    console.log("Android payment failed");

    hideProcessing();

    const btn = document.querySelector(".checkout-action-bar button");
    if (btn) {
        btn.disabled = false;
        btn.innerText = "Place Order";
    }

    alert("Payment cancelled or failed");
};


// ================= ANDROID NATIVE PAYMENT CALLBACK =================

window.onAndroidPaymentSuccess = function(orderNo) {

    console.log("Android payment success:", orderNo);

    const cartKey = getCartKey();
    localStorage.removeItem(cartKey);
    localStorage.removeItem("qcom_bill");

    window.location.href = "/qcom/order-success?order=" + orderNo;
};

window.onAndroidPaymentFailed = function() {
    console.log("Android payment failed");

    hideProcessing();

    const btn = document.querySelector(".checkout-action-bar button");
    if (btn) {
        btn.disabled = false;
        btn.innerText = "Place Order";
    }

    alert("Payment cancelled or failed");
};
