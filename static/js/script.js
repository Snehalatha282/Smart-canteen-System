/**
 * SMART CANTEEN ORDERING SYSTEM - CLIENT-SIDE JAVASCRIPT
 * Handles payment simulation, dynamic status polling, cart interactions, and UI enhancements.
 */

document.addEventListener('DOMContentLoaded', function () {
  // 1. Auto-dismiss flash messages after 5 seconds
  const alerts = document.querySelectorAll('.alert-dismissible');
  alerts.forEach(function (alert) {
    setTimeout(function () {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      if (bsAlert) {
        bsAlert.close();
      }
    }, 5000);
  });

  // 2. Checkout Payment Selection Logic
  const paymentOptions = document.querySelectorAll('input[name="payment_method"]');
  const upiDetailsSection = document.getElementById('upi-details-section');
  const cashDetailsSection = document.getElementById('cash-details-section');

  function updatePaymentUI() {
    if (!paymentOptions.length) return;

    let selectedValue = 'Cash at Counter';
    paymentOptions.forEach(radio => {
      const card = radio.closest('.payment-card-option');
      if (card) {
        if (radio.checked) {
          card.classList.add('selected');
          selectedValue = radio.value;
        } else {
          card.classList.remove('selected');
        }
      }
    });

    if (upiDetailsSection && cashDetailsSection) {
      if (selectedValue === 'UPI (Simulation)') {
        upiDetailsSection.style.display = 'block';
        cashDetailsSection.style.display = 'none';
      } else {
        upiDetailsSection.style.display = 'none';
        cashDetailsSection.style.display = 'block';
      }
    }
  }

  paymentOptions.forEach(radio => {
    radio.addEventListener('change', updatePaymentUI);
    // Click on parent card triggers radio check
    const card = radio.closest('.payment-card-option');
    if (card) {
      card.addEventListener('click', function () {
        radio.checked = true;
        updatePaymentUI();
      });
    }
  });

  // Initialize payment UI on page load
  updatePaymentUI();

  // 3. Real-Time Order Status Polling (on Order Tracking page)
  const trackContainer = document.getElementById('order-tracking-container');
  if (trackContainer) {
    const orderNumber = trackContainer.dataset.orderNumber;
    const currentStatusEl = document.getElementById('order-current-status-text');
    const paymentStatusEl = document.getElementById('order-payment-status-text');

    const statusSteps = ['Pending', 'Confirmed', 'Preparing', 'Ready for Pickup', 'Completed'];

    function pollOrderStatus() {
      fetch(`/api/orders/${orderNumber}/status`)
        .then(response => {
          if (!response.ok) throw new Error('Network response not ok');
          return response.json();
        })
        .then(data => {
          if (!data || !data.order_status) return;

          const newStatus = data.order_status;
          if (currentStatusEl) {
            currentStatusEl.textContent = newStatus;
          }

          if (paymentStatusEl && data.payment_status) {
            paymentStatusEl.textContent = data.payment_status;
          }

          // Update Stepper Visuals
          const currentIndex = statusSteps.indexOf(newStatus);
          const stepsElements = document.querySelectorAll('.stepper-step');

          if (newStatus === 'Cancelled') {
            stepsElements.forEach(step => {
              step.classList.remove('active', 'completed');
            });
            const badge = document.querySelector('.status-badge-container');
            if (badge) {
              badge.innerHTML = '<span class="status-badge status-cancelled">Cancelled</span>';
            }
            return;
          }

          stepsElements.forEach((step, idx) => {
            const stepName = step.dataset.step;
            const stepIndex = statusSteps.indexOf(stepName);

            step.classList.remove('active', 'completed');
            if (stepIndex < currentIndex) {
              step.classList.add('completed');
            } else if (stepIndex === currentIndex) {
              step.classList.add('active');
            }
          });

          // Stop polling if completed or cancelled
          if (newStatus === 'Completed' || newStatus === 'Cancelled') {
            console.log('Order reached terminal state:', newStatus);
            clearInterval(pollInterval);
          }
        })
        .catch(err => console.debug('Polling error (harmless):', err));
    }

    // Poll every 4 seconds
    const pollInterval = setInterval(pollOrderStatus, 4000);
  }

  // 4. Quantity buttons in detail page
  const qtyMinusBtn = document.getElementById('btn-qty-minus');
  const qtyPlusBtn = document.getElementById('btn-qty-plus');
  const qtyInput = document.getElementById('input-quantity');

  if (qtyMinusBtn && qtyPlusBtn && qtyInput) {
    qtyMinusBtn.addEventListener('click', function () {
      let val = parseInt(qtyInput.value) || 1;
      if (val > 1) {
        qtyInput.value = val - 1;
      }
    });

    qtyPlusBtn.addEventListener('click', function () {
      let val = parseInt(qtyInput.value) || 1;
      if (val < 50) {
        qtyInput.value = val + 1;
      }
    });
  }

  // 5. UPI Simulator Helper: Quick Test UPI Fill
  const quickUpiBtns = document.querySelectorAll('.btn-quick-upi');
  const upiInput = document.getElementById('upi_id_input');
  quickUpiBtns.forEach(btn => {
    btn.addEventListener('click', function () {
      if (upiInput) {
        upiInput.value = this.dataset.upi;
      }
    });
  });
});
