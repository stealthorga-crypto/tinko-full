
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
        }
    } catch (e) {
        console.error("Failed to load profile for navbar:", e);
    }
});

function updateProfileUI(profile) {
    const name = profile.business_name || profile.full_name || "User";
    const email = profile.email || "";
    const phone = profile.mobile || "";

    // Initials
    const initials = name.split(" ").map(n => n[0]).join("").substring(0, 2).toUpperCase();

    // Update Navbar Elements if they exist
    const navName = document.getElementById("navProfileName");
    const navInitials = document.getElementById("navProfileInitials");

    if (navName) navName.textContent = name;
    if (navInitials) navInitials.textContent = initials;

    // Update Dropdown Elements if they exist
    const ddName = document.getElementById("dropdownName");
    const ddEmail = document.getElementById("dropdownEmail");
    const ddPhone = document.getElementById("dropdownPhone");

    if (ddName) ddName.textContent = name;
    if (ddEmail) ddEmail.textContent = email;
    if (ddPhone) ddPhone.textContent = phone;
}
