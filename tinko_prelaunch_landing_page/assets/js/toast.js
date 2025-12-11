const stores = ["Fashion Store", "Saree Label", "D2C Brand", "Electronics Shop", "Shoe Brand"];
const amounts = [1200, 4500, 890, 12500, 3200, 6700];

function showToast() {
    const toast = document.getElementById('toast');
    const text = document.getElementById('toast-text');

    if (!toast || !text) return;

    const store = stores[Math.floor(Math.random() * stores.length)];
    const amount = amounts[Math.floor(Math.random() * amounts.length)];

    const fmtAmount = new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR',
        maximumFractionDigits: 0
    }).format(amount);

    text.innerHTML = `${fmtAmount} for a ${store}`;

    // Slide In
    toast.classList.remove('translate-y-32', 'opacity-0');

    // Wait then Slide Out
    setTimeout(() => {
        toast.classList.add('translate-y-32', 'opacity-0');
    }, 5000);
}

// Loop the toast
setTimeout(() => {
    showToast();
    setInterval(showToast, 15000);
}, 2000);
