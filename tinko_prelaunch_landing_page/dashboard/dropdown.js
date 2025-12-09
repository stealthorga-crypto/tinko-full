function toggleProfileMenu(e) {
    if (e) e.stopPropagation();
    const menu = document.getElementById('profileDropdown');
    const btn = document.getElementById('profileMenuBtn');

    if (!menu || !btn) return;

    const isHidden = menu.classList.contains('invisible');

    if (isHidden) {
        menu.classList.remove('invisible', 'opacity-0', 'scale-95');
        menu.classList.add('opacity-100', 'scale-100');
        btn.classList.add('bg-brand-50', 'shadow-glow');

        // Sync initials if present
        const navInitials = document.getElementById('navProfileInitials');
        const dropInitials = document.getElementById('dropdownInitials');
        if (navInitials && dropInitials) {
            dropInitials.textContent = navInitials.textContent;
        }
    } else {
        closeProfileMenu();
    }
}

function closeProfileMenu() {
    const menu = document.getElementById('profileDropdown');
    const btn = document.getElementById('profileMenuBtn');

    if (menu) {
        menu.classList.add('invisible', 'opacity-0', 'scale-95');
        menu.classList.remove('opacity-100', 'scale-100');
    }
    if (btn) {
        btn.classList.remove('bg-brand-50', 'shadow-glow');
    }
}

// Mobile Menu Toggle
function toggleMobileMenu(e) {
    if (e) e.stopPropagation();
    const menu = document.getElementById('mobileMenu');
    if (menu) {
        menu.classList.toggle('hidden');
    }
}

document.addEventListener('click', (e) => {
    // Close Profile Dropdown
    const menu = document.getElementById('profileDropdown');
    const btn = document.getElementById('profileMenuBtn');

    if (menu && !menu.classList.contains('invisible')) {
        if (!menu.contains(e.target) && !btn.contains(e.target)) {
            closeProfileMenu();
        }
    }

    // Close Mobile Menu if clicking outside
    const mobileMenu = document.getElementById('mobileMenu');
    const mobileBtn = document.getElementById('mobileMenuBtn');
    if (mobileMenu && !mobileMenu.classList.contains('hidden')) {
        if (!mobileMenu.contains(e.target) && (!mobileBtn || !mobileBtn.contains(e.target))) {
            mobileMenu.classList.add('hidden');
        }
    }
});
