
document.addEventListener("DOMContentLoaded", async () => {
    const API_BASE = (() => {
        const h = window.location.hostname;
        if (!h || h === 'localhost' || h === '127.0.0.1') return "http://127.0.0.1:8000";
        return 'https://tinko-clean-backend.onrender.com';
    })();

    const token = localStorage.getItem("tinko_access_token");
    if (!token) return;

    try {
        const res = await fetch(`${API_BASE}/v1/customer/profile`, {
            headers: { "Authorization": "Bearer " + token }
        });

        if (res.ok) {
            const profile = await res.json();
            updateProfileUI(profile);

            // ALSO populate the gateway settings if we are on settings page
            if (window.location.pathname.includes('settings.html') && typeof populateGatewaySettings === 'function') {
                populateGatewaySettings(profile);
            }
        }
    } catch (e) {
        console.error("Failed to load profile for navbar:", e);
    }
});

function updateProfileUI(profile) {
    // Logic: Prefer full_name, fall back to business_name, then email user part, then "User"
    let displayName = profile.full_name;

    if (!displayName && profile.email) {
        // Try to derive name from email if full_name is missing
        const parts = profile.email.split("@")[0].split(".");
        // Capitalize first letter
        displayName = parts.map(p => p.charAt(0).toUpperCase() + p.slice(1)).join(" ");
    }

    if (!displayName) {
        displayName = profile.business_name || "User";
    }

    const email = profile.email || "";
    const phone = profile.mobile || "";

    // Initials (First letter of first and last name)
    const nameParts = displayName.trim().split(" ");
    let initials = nameParts[0][0].toUpperCase();
    if (nameParts.length > 1) {
        initials += nameParts[nameParts.length - 1][0].toUpperCase();
    }

    // First Name for Navbar
    const firstName = nameParts[0];

    // Update Navbar Elements if they exist
    const navName = document.getElementById("navProfileName");
    const navInitials = document.getElementById("navProfileInitials");

    if (navName) navName.textContent = firstName; // Show First Name in Navbar
    if (navInitials) navInitials.textContent = initials;

    // Update Dropdown Elements if they exist
    const ddName = document.getElementById("dropdownName");
    const ddEmail = document.getElementById("dropdownEmail");
    const ddPhone = document.getElementById("dropdownPhone");

    if (ddName) ddName.textContent = displayName; // Show Full Name in Dropdown
    if (ddEmail) ddEmail.textContent = email;
    if (ddPhone) ddPhone.textContent = phone;

    // Update Settings Page Profile Section
    const pName = document.getElementById("profileName");
    const pEmail = document.getElementById("profileEmail");

    if (pName) pName.textContent = displayName;
    if (pEmail) pEmail.textContent = email;
}
