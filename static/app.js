const cart = [];

const refs = {
  customerName: document.getElementById('customerName'),
  coffeeType: document.getElementById('coffeeType'),
  milk: document.getElementById('milk'),
  sugar: document.getElementById('sugar'),
  ice: document.getElementById('ice'),
  milkValue: document.getElementById('milkValue'),
  sugarValue: document.getElementById('sugarValue'),
  iceValue: document.getElementById('iceValue'),
  quantity: document.getElementById('quantity'),
  unitPrice: document.getElementById('unitPrice'),
  addToCartBtn: document.getElementById('addToCartBtn'),
  placeOrderBtn: document.getElementById('placeOrderBtn'),
  cartItems: document.getElementById('cartItems'),
  cartTotal: document.getElementById('cartTotal'),
  status: document.getElementById('status'),
  receipt: document.getElementById('receipt'),
  orderNumber: document.getElementById('orderNumber'),
  qrImage: document.getElementById('qrImage')
};

function updateRangeLabels() {
  refs.milkValue.textContent = refs.milk.value;
  refs.sugarValue.textContent = refs.sugar.value;
  refs.iceValue.textContent = refs.ice.value;
}

function renderCart() {
  refs.cartItems.innerHTML = '';
  let total = 0;

  cart.forEach((item, index) => {
    const lineTotal = item.quantity * item.unit_price;
    total += lineTotal;

    const li = document.createElement('li');
    li.innerHTML = `
      <div>
        <strong>${item.coffee_type}</strong> x${item.quantity}<br />
        Milk ${item.milk}% • Sugar ${item.sugar} tsp • Ice ${item.ice}%
      </div>
      <div>
        $${lineTotal.toFixed(2)}
        <button data-index="${index}" class="remove-btn" type="button">Remove</button>
      </div>
    `;
    refs.cartItems.appendChild(li);
  });

  refs.cartTotal.textContent = total.toFixed(2);

  document.querySelectorAll('.remove-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      const index = Number(btn.dataset.index);
      cart.splice(index, 1);
      renderCart();
    });
  });
}

function addToCart() {
  const item = {
    coffee_type: refs.coffeeType.value,
    milk: Number(refs.milk.value),
    sugar: Number(refs.sugar.value),
    ice: Number(refs.ice.value),
    quantity: Number(refs.quantity.value || 1),
    unit_price: Number(refs.unitPrice.value || 4.5)
  };

  cart.push(item);
  renderCart();
  refs.status.textContent = 'Drink added to cart.';
}

async function placeOrder() {
  if (!cart.length) {
    refs.status.textContent = 'Please add at least one drink before placing an order.';
    return;
  }

  refs.status.textContent = 'Placing order...';

  const payload = {
    customer_name: refs.customerName.value,
    items: cart
  };

  const response = await fetch('/api/orders', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });

  const data = await response.json();

  if (!response.ok) {
    refs.status.textContent = data.error || 'Order failed.';
    return;
  }

  refs.status.textContent = `Order ${data.order_number} placed successfully.`;
  refs.orderNumber.textContent = data.order_number;
  refs.qrImage.src = `data:image/png;base64,${data.qr_base64}`;
  refs.receipt.classList.remove('hidden');

  cart.length = 0;
  renderCart();
}

refs.milk.addEventListener('input', updateRangeLabels);
refs.sugar.addEventListener('input', updateRangeLabels);
refs.ice.addEventListener('input', updateRangeLabels);
refs.addToCartBtn.addEventListener('click', addToCart);
refs.placeOrderBtn.addEventListener('click', placeOrder);

updateRangeLabels();
renderCart();
