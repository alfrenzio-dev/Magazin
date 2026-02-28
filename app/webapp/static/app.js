// Telegram WebApp initialization
const tg = window.Telegram.WebApp;
tg.ready();
tg.expand();

const API_BASE = '';
let cart = JSON.parse(localStorage.getItem('cart')) || [];
let currentCategory = null;
let currentProduct = null;

// Update cart count in header
function updateCartCount() {
    const count = cart.reduce((sum, item) => sum + item.quantity, 0);
    document.getElementById('cart-count').textContent = `(${count})`;
}

// Show page by name
async function showPage(pageName, param = null) {
    const main = document.getElementById('main-content');
    main.innerHTML = '<div class="loading">Loading...</div>';

    try {
        switch (pageName) {
            case 'categories':
                await loadCategories(main);
                break;
            case 'products':
                await loadProducts(main, param);
                break;
            case 'product':
                await loadProductDetail(main, param);
                break;
            case 'cart':
                loadCart(main);
                break;
            case 'checkout':
                await loadCheckout(main);
                break;
            case 'orders':
                await loadOrders(main);
                break;
            case 'order':
                await loadOrderDetail(main, param);
                break;
            default:
                await loadCategories(main);
        }
    } catch (error) {
        main.innerHTML = `<div class="error">Error: ${error.message}</div>`;
    }
}

// Load categories
async function loadCategories(container) {
    const res = await fetch(`${API_BASE}/api/categories`);
    const categories = await res.json();

    if (categories.length === 0) {
        container.innerHTML = '<div class="loading">No categories available</div>';
        return;
    }

    container.innerHTML = '<h2>Categories</h2>';
    categories.forEach(cat => {
        const card = document.createElement('div');
        card.className = 'card';
        card.innerHTML = `
            <h3>${escapeHtml(cat.name)}</h3>
            <p>${cat.is_active ? 'Active' : 'Inactive'}</p>
            <button onclick="showPage('products', ${cat.id})">View Products</button>
        `;
        container.appendChild(card);
    });
}

// Load products by category
async function loadProducts(container, categoryId) {
    const res = await fetch(`${API_BASE}/api/products/category/${categoryId}`);
    const products = await res.json();

    container.innerHTML = `
        <button class="back-btn btn-secondary" onclick="showPage('categories')">← Back to Categories</button>
        <h2>Products</h2>
    `;

    if (products.length === 0) {
        container.innerHTML += '<div class="loading">No products available</div>';
        return;
    }

    products.forEach(prod => {
        const card = document.createElement('div');
        card.className = 'card';
        const price = prod.inventory ? parseFloat(prod.inventory.price).toFixed(2) : 'N/A';
        const qty = prod.inventory ? prod.inventory.quantity : 0;
        card.innerHTML = `
            <h3>${escapeHtml(prod.name)}</h3>
            <p>${escapeHtml(prod.description || 'No description')}</p>
            <p class="price">$${price}</p>
            <p>Stock: ${qty}</p>
            <button onclick="showPage('product', ${prod.id})">View Details</button>
        `;
        container.appendChild(card);
    });
}

// Load product detail
async function loadProductDetail(container, productId) {
    const res = await fetch(`${API_BASE}/api/products/${productId}`);
    const product = await res.json();

    currentProduct = product;
    const price = product.inventory ? parseFloat(product.inventory.price).toFixed(2) : 'N/A';
    const qty = product.inventory ? product.inventory.quantity : 0;

    container.innerHTML = `
        <button class="back-btn btn-secondary" onclick="showPage('products', ${product.category_id})">← Back</button>
        <div class="product-detail">
            <h2>${escapeHtml(product.name)}</h2>
            <p class="price">$${price}</p>
            <p class="description">${escapeHtml(product.description || 'No description')}</p>
            <p>Stock: ${qty}</p>
            ${qty > 0 ? `<button onclick="addToCart(${product.id})">Add to Cart</button>` : '<button disabled>Out of Stock</button>'}
        </div>
        <div class="reviews-section">
            <h3>Reviews</h3>
            <div id="reviews-list"></div>
            <button class="btn-secondary" onclick="showReviewForm(${product.id})">Write a Review</button>
        </div>
    `;

    // Load reviews
    loadReviews(productId);
}

// Load reviews for product
async function loadReviews(productId) {
    try {
        const res = await fetch(`${API_BASE}/api/reviews/product/${productId}`);
        const reviews = await res.json();
        const container = document.getElementById('reviews-list');
        
        if (reviews.length === 0) {
            container.innerHTML = '<p>No reviews yet</p>';
            return;
        }

        container.innerHTML = '';
        reviews.forEach(review => {
            const div = document.createElement('div');
            div.className = 'review-card';
            const stars = '★'.repeat(review.rating) + '☆'.repeat(5 - review.rating);
            div.innerHTML = `
                <div class="rating">${stars}</div>
                <div class="comment">${escapeHtml(review.comment || '')}</div>
                <div class="date">${new Date(review.created_at).toLocaleDateString()}</div>
            `;
            container.appendChild(div);
        });
    } catch (e) {
        console.error('Failed to load reviews');
    }
}

// Show review form
async function showReviewForm(productId) {
    const userId = tg.initDataUnsafe?.user?.id;
    if (!userId) {
        tg.showAlert('Please open the shop from Telegram');
        return;
    }

    const container = document.getElementById('reviews-list');
    container.innerHTML = `
        <div class="card">
            <h4>Write a Review</h4>
            <div class="form-group">
                <label>Rating</label>
                <div class="rating-stars" id="rating-stars">
                    ${[1,2,3,4,5].map(n => `<span data-rating="${n}" onclick="setRating(${n})">☆</span>`).join('')}
                </div>
            </div>
            <div class="form-group">
                <label>Comment</label>
                <textarea id="review-comment" placeholder="Your review..."></textarea>
            </div>
            <button onclick="submitReview(${productId})">Submit Review</button>
            <button class="btn-secondary" onclick="loadReviews(${productId})">Cancel</button>
        </div>
    `;
}

let selectedRating = 0;
function setRating(rating) {
    selectedRating = rating;
    const stars = document.querySelectorAll('#rating-stars span');
    stars.forEach((s, i) => {
        s.textContent = i < rating ? '★' : '☆';
        s.classList.toggle('active', i < rating);
    });
}

async function submitReview(productId) {
    if (selectedRating < 1) {
        tg.showAlert('Please select a rating');
        return;
    }

    const userId = tg.initDataUnsafe?.user?.id;
    const comment = document.getElementById('review-comment').value;

    try {
        const res = await fetch(`${API_BASE}/api/reviews/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-Telegram-ID': userId.toString()
            },
            body: JSON.stringify({
                product_id: productId,
                rating: selectedRating,
                comment: comment
            })
        });

        if (res.ok) {
            tg.showAlert('Review submitted!');
            loadReviews(productId);
        } else {
            const err = await res.json();
            tg.showAlert(err.detail || 'Failed to submit review');
        }
    } catch (e) {
        tg.showAlert('Failed to submit review');
    }
}

// Add to cart
function addToCart(productId) {
    const existing = cart.find(item => item.product_id === productId);
    if (existing) {
        existing.quantity++;
    } else {
        cart.push({ product_id: productId, quantity: 1, product: currentProduct });
    }
    localStorage.setItem('cart', JSON.stringify(cart));
    updateCartCount();
    tg.showAlert('Added to cart!');
}

// Load cart page
function loadCart(container) {
    container.innerHTML = '<h2>Shopping Cart</h2>';

    if (cart.length === 0) {
        container.innerHTML += '<p>Your cart is empty</p>';
        container.innerHTML += '<button onclick="showPage(\'categories\')">Browse Products</button>';
        return;
    }

    let total = 0;
    cart.forEach((item, index) => {
        const price = item.product?.inventory ? parseFloat(item.product.inventory.price) : 0;
        const itemTotal = price * item.quantity;
        total += itemTotal;

        const div = document.createElement('div');
        div.className = 'cart-item';
        div.innerHTML = `
            <div>
                <strong>${escapeHtml(item.product?.name || 'Unknown')}</strong>
                <br>
                $${price.toFixed(2)} × ${item.quantity} = $${itemTotal.toFixed(2)}
            </div>
            <div>
                <button class="btn-secondary" onclick="updateCartQuantity(${index}, ${item.quantity - 1})">-</button>
                <button class="btn-secondary" onclick="updateCartQuantity(${index}, ${item.quantity + 1})">+</button>
                <button onclick="removeFromCart(${index})">🗑️</button>
            </div>
        `;
        container.appendChild(div);
    });

    container.innerHTML += `
        <div class="cart-total">Total: $${total.toFixed(2)}</div>
        <button style="margin-top: 16px; width: 100%" onclick="showPage('checkout')">Proceed to Checkout</button>
    `;
}

function updateCartQuantity(index, newQty) {
    if (newQty <= 0) {
        removeFromCart(index);
        return;
    }
    cart[index].quantity = newQty;
    localStorage.setItem('cart', JSON.stringify(cart));
    updateCartCount();
    showPage('cart');
}

function removeFromCart(index) {
    cart.splice(index, 1);
    localStorage.setItem('cart', JSON.stringify(cart));
    updateCartCount();
    showPage('cart');
}

// Load checkout page
async function loadCheckout(container) {
    if (cart.length === 0) {
        container.innerHTML = '<p>Your cart is empty</p>';
        container.innerHTML += '<button onclick="showPage(\'categories\')">Browse Products</button>';
        return;
    }

    // Calculate total from server
    let total = 0;
    for (const item of cart) {
        const res = await fetch(`${API_BASE}/api/products/${item.product_id}`);
        const product = await res.json();
        const price = product.inventory ? parseFloat(product.inventory.price) : 0;
        total += price * item.quantity;
    }

    container.innerHTML = `
        <h2>Checkout</h2>
        <div class="card">
            <p>Total: <strong>$${total.toFixed(2)}</strong></p>
        </div>
        <div class="form-group">
            <label>Name</label>
            <input type="text" id="checkout-name" value="${tg.initDataUnsafe?.user?.first_name || ''}" required>
        </div>
        <div class="form-group">
            <label>Phone</label>
            <input type="tel" id="checkout-phone" value="${tg.initDataUnsafe?.user?.phone || ''}" required>
        </div>
        <div class="form-group">
            <label>Payment Type</label>
            <select id="checkout-payment" onchange="toggleAddressField()">
                <option value="cash">CASH (Pay in store)</option>
                <option value="manual_transfer">MANUAL_TRANSFER (Bank transfer)</option>
            </select>
        </div>
        <div class="form-group hidden" id="address-group">
            <label>Address (required for bank transfer)</label>
            <textarea id="checkout-address" placeholder="Enter your address"></textarea>
        </div>
        <button onclick="submitOrder()" style="width: 100%">Place Order</button>
    `;
}

function toggleAddressField() {
    const paymentType = document.getElementById('checkout-payment').value;
    const addressGroup = document.getElementById('address-group');
    if (paymentType === 'manual_transfer') {
        addressGroup.classList.remove('hidden');
    } else {
        addressGroup.classList.add('hidden');
    }
}

async function submitOrder() {
    const userId = tg.initDataUnsafe?.user?.id;
    if (!userId) {
        tg.showAlert('Please open the shop from Telegram');
        return;
    }

    const name = document.getElementById('checkout-name').value.trim();
    const phone = document.getElementById('checkout-phone').value.trim();
    const paymentType = document.getElementById('checkout-payment').value;
    const address = document.getElementById('checkout-address').value.trim();

    if (!name || !phone) {
        tg.showAlert('Please fill in name and phone');
        return;
    }

    if (paymentType === 'manual_transfer' && !address) {
        tg.showAlert('Please enter address for bank transfer');
        return;
    }

    const orderItems = cart.map(item => ({
        product_id: item.product_id,
        quantity: item.quantity
    }));

    try {
        const res = await fetch(`${API_BASE}/api/orders/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-Telegram-ID': userId.toString()
            },
            body: JSON.stringify({
                name: name,
                phone: phone,
                payment_type: paymentType,
                address: paymentType === 'manual_transfer' ? address : null,
                items: orderItems
            })
        });

        if (res.ok) {
            cart = [];
            localStorage.setItem('cart', '[]');
            updateCartCount();
            tg.showAlert('Order placed successfully!');
            showPage('orders');
        } else {
            const err = await res.json();
            tg.showAlert(err.detail || 'Failed to place order');
        }
    } catch (e) {
        tg.showAlert('Failed to place order');
    }
}

// Load orders page
async function loadOrders(container) {
    const userId = tg.initDataUnsafe?.user?.id;
    if (!userId) {
        container.innerHTML = '<p>Please open from Telegram</p>';
        return;
    }

    try {
        const res = await fetch(`${API_BASE}/api/orders/my`, {
            headers: {
                'X-Telegram-ID': userId.toString()
            }
        });

        if (!res.ok) {
            container.innerHTML = '<p>No orders found</p>';
            return;
        }

        const orders = await res.json();
        container.innerHTML = '<h2>My Orders</h2>';

        if (orders.length === 0) {
            container.innerHTML += '<p>No orders yet</p>';
            container.innerHTML += '<button onclick="showPage(\'categories\')">Start Shopping</button>';
            return;
        }

        orders.forEach(order => {
            const div = document.createElement('div');
            div.className = 'card';
            div.innerHTML = `
                <p><strong>Order #${order.id}</strong></p>
                <p>Date: ${new Date(order.created_at).toLocaleDateString()}</p>
                <p>Total: $${parseFloat(order.total_price).toFixed(2)}</p>
                <p>Status: <span class="order-status status-${order.status}">${order.status}</span></p>
                <button onclick="showPage('order', ${order.id})">View Details</button>
            `;
            container.appendChild(div);
        });
    } catch (e) {
        container.innerHTML = '<p>Error loading orders</p>';
    }
}

// Load order detail
async function loadOrderDetail(container, orderId) {
    const userId = tg.initDataUnsafe?.user?.id;

    try {
        const res = await fetch(`${API_BASE}/api/orders/${orderId}`, {
            headers: {
                'X-Telegram-ID': userId.toString()
            }
        });

        const order = await res.json();

        container.innerHTML = `
            <button class="back-btn btn-secondary" onclick="showPage('orders')">← Back to Orders</button>
            <div class="card">
                <h3>Order #${order.id}</h3>
                <p>Date: ${new Date(order.created_at).toLocaleString()}</p>
                <p>Status: <span class="order-status status-${order.status}">${order.status}</span></p>
                <p>Payment: ${order.payment_type}</p>
                ${order.address ? `<p>Address: ${escapeHtml(order.address)}</p>` : ''}
                <h4>Items:</h4>
                <ul>
                    ${order.items.map(item => `
                        <li>${item.product_id} - $${parseFloat(item.price_at_purchase).toFixed(2)} × ${item.quantity}</li>
                    `).join('')}
                </ul>
                <p class="cart-total">Total: $${parseFloat(order.total_price).toFixed(2)}</p>
            </div>
        `;

        // Show review button for completed orders
        if (order.status === 'completed') {
            container.innerHTML += '<button class="btn-secondary" onclick="reviewOrderItems(' + orderId + ')">Write Reviews</button>';
        }
    } catch (e) {
        container.innerHTML = '<p>Error loading order</p>';
    }
}

function reviewOrderItems(orderId) {
    showPage('categories');
    tg.showAlert('You can write reviews from product pages');
}

// Utility: Escape HTML
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Initialize
updateCartCount();
showPage('categories');
