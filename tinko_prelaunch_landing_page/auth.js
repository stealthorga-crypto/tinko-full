// ============================================================================
// TINKO AUTH.JS — CLEAN, STABLE, PRODUCTION READY
// ============================================================================
// This version fixes:
//   - blank popup issues
//   - inconsistent redirect issues
//   - login/signup routing
//   - onboarding flow
//   - token handling & caching
//   - local dev vs production
//
// CORE FLOW:
//   login.html  → loginWithPopup → processLogin()
//   processLogin() → call /v1/customer/profile
//   Backend tells if onboarding is complete
//   Then frontend redirects:
//
//       new user → onboarding.html
//       existing user → dashboard/index.html
//
// No more stuck screens, white popups, or silent failures.
// ============================================================================



// -----------------------------------------------------------------------------
// 1. CONFIG
// -----------------------------------------------------------------------------

const AUTH0_DOMAIN = "dev-ukr8ritsk6nfv768.us.auth0.com";
const AUTH0_CLIENT_ID = "mwXrWjQ75jsqOQLxiTgESqLBhAU4yMS0";


// API URL DETECTION
const API_BASE = (() => {
    const hostname = window.location.hostname;

    // Running locally
    if (
        hostname === "localhost" ||
        hostname === "127.0.0.1"
    ) {
        return "http://127.0.0.1:8000";
    }

    // Otherwise → production on Render
    return "https://tinko-2.onrender.com";
})();

const PROFILE_URL = `${API_BASE}/v1/customer/profile`;

let auth0Client = null;
let isLoggingIn = false; // Prevent double-clicks



// -----------------------------------------------------------------------------
// 2. INITIALIZE AUTH0 CLIENT
// -----------------------------------------------------------------------------

async function initAuth() {
    try {
        console.log("Initializing Auth0 with redirect_uri:", window.location.origin);

        auth0Client = await auth0.createAuth0Client({
            domain: AUTH0_DOMAIN,
            clientId: AUTH0_CLIENT_ID,
            cacheLocation: "localstorage",
            useRefreshTokens: true,
            authorizationParams: {
                redirect_uri: window.location.origin + "/login.html"
            }
        });

        console.log("Auth0 client ready.");

        // If already logged in → DO NOT process immediately.
        // Let the user lick "Login" to verify intent.
        // const isLoggedIn = await auth0Client.isAuthenticated();
        // if (isLoggedIn) {
        //    console.log("User already logged in. Processing...");
        //    await processLogin();
        // }

    } catch (err) {
        console.error("AUTH0 INIT ERROR:", err);
        showError("Auth0 failed to initialize. Check console logs.");
    }
}



// -----------------------------------------------------------------------------
// 3. LOGIN BUTTON HANDLER
// -----------------------------------------------------------------------------

async function startLogin() {
    if (isLoggingIn) return; // Prevent multiple clicks

    const loginBtn = document.getElementById('loginBtn');
    const loginBtnText = document.getElementById('loginBtnText');
    const originalText = loginBtnText ? loginBtnText.innerText : "Continue with Tinko ID";

    try {
        isLoggingIn = true;
        if (loginBtn) {
            loginBtn.style.opacity = "0.7";
            loginBtn.style.cursor = "wait";
            if (loginBtnText) loginBtnText.innerText = "Please wait...";
        }

        const urlParams = new URLSearchParams(window.location.search);
        const intent = urlParams.get("intent");

        const popupOptions = {};

        // REMOVED: intent === 'signup' logic. We now use Unified Login.

        console.log("Opening Auth0 popup…", popupOptions);
        await auth0Client.loginWithPopup(popupOptions);

        console.log("Login completed. Checking user state…");

        const isLoggedIn = await auth0Client.isAuthenticated();
        if (isLoggedIn) {
            await processLogin();
        } else {
            showError("Login popup closed or failed.");
        }

    } catch (err) {
        console.error("LOGIN ERROR:", err);
        // Only show error if it's not a "Popup closed" user action
        if (err.message !== "Popup closed") {
            showError("Login failed. Check console.");
        }
    } finally {
        isLoggingIn = false;
        if (loginBtn) {
            loginBtn.style.opacity = "1";
            loginBtn.style.cursor = "pointer";
            if (loginBtnText) loginBtnText.innerText = originalText;
        }
    }
}



// -----------------------------------------------------------------------------
// 4. PROCESS LOGIN & REDIRECT
// -----------------------------------------------------------------------------

async function processLogin() {
    try {
        console.log("Retrieving ID token…");

        const claims = await auth0Client.getIdTokenClaims();
        const token = claims.__raw; // JWT

        console.log("Token obtained.");
        localStorage.setItem("tinko_access_token", token);

        console.log("Fetching profile:", PROFILE_URL);

        const res = await fetch(PROFILE_URL, {
            method: "GET",
            headers: { Authorization: "Bearer " + token }
        });

        // BASE PATH (folder where login.html lives)
        const basePath = window.location.pathname.substring(
            0,
            window.location.pathname.lastIndexOf("/")
        );

        if (res.ok) {
            const profile = await res.json();

            console.log("Profile fetched:", profile);

            // Backend signals user progress:
            if (profile.onboarding_complete === true) {
                console.log("Redirect → Dashboard");
                window.location.href = `${basePath}/dashboard/index.html`;
            } else {
                console.log("Redirect → Onboarding");
                window.location.href = `${basePath}/dashboard/onboarding.html`;
            }

        } else {
            // ERROR HANDLING (Do NOT blindly redirect to onboarding)
            console.warn("Profile fetch failed with status:", res.status);

            if (res.status === 401 || res.status === 403) {
                showError("Authentication failed. Please try logging in again.");
                localStorage.removeItem("tinko_access_token");
            } else {
                showError(`Login error: Server returned ${res.status}`);
            }
        }

    } catch (err) {
        console.error("PROCESS LOGIN ERROR:", err);
        showError("Login flow failed.");
    }
}



// -----------------------------------------------------------------------------
// 5. LOGOUT HANDLER (Optional)
// -----------------------------------------------------------------------------

async function startLogout() {
    try {
        await auth0Client.logout({
            logoutParams: {
                returnTo: window.location.origin + "/index.html"
            }
        });
    } catch (err) {
        console.error("LOGOUT ERROR:", err);
        showError("Logout failed.");
    }
}



// -----------------------------------------------------------------------------
// 6. UTILITY
// -----------------------------------------------------------------------------

function showError(msg) {
    alert(msg);
}



// -----------------------------------------------------------------------------
// 7. INIT ON PAGE LOAD
// -----------------------------------------------------------------------------

window.onload = async () => {
    // 1. Unified Flow (No UI updates needed)

    // 2. Attach Event Listener (Fixes broken button)
    const loginBtn = document.getElementById('loginBtn');
    if (loginBtn) {
        loginBtn.addEventListener('click', startLogin);
        console.log("Login button listener attached.");
    }

    // 3. Init Auth0
    await initAuth();
};

