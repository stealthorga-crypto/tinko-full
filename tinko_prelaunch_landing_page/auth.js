// -------------------------------
// TINKO AUTH0 LOGIN CONTROLLER
// -------------------------------

// UPDATE THESE
const AUTH0_DOMAIN = "dev-ukr8ritsk6nfv768.us.auth0.com";
const AUTH0_CLIENT_ID = "mwXrWjQ75jsqOQLxiTgESqLBhAU4yMS0";
const AUTH0_AUDIENCE = "https://api.tinko.in"; // Must match backend expectation

const API_BASE = (() => {
  const hostname = window.location.hostname;

  if (!hostname || hostname === "localhost" || hostname === "127.0.0.1") {
    return "http://127.0.0.1:8000";
  }
  return "https://tinko-2.onrender.com";
})();

const PROFILE_URL = `${API_BASE}/v1/customer/profile`;

let auth0Client = null;

// -----------------------------------
// Initialize Auth0
// -----------------------------------
async function initAuth() {
  try {
    auth0Client = await auth0.createAuth0Client({
      domain: AUTH0_DOMAIN,
      clientId: AUTH0_CLIENT_ID,
      authorizationParams: {
        redirect_uri: window.location.origin + window.location.pathname
      }
    });

    // If redirected from Auth0
    if (window.location.search.includes("code=") && window.location.search.includes("state=")) {
      await auth0Client.handleRedirectCallback();
      window.history.replaceState({}, document.title, "/");
    }

    const isLoggedIn = await auth0Client.isAuthenticated();

    if (isLoggedIn) {
      await processLogin();
    }
  } catch (err) {
    console.error("Auth0 Init Error:", err);
    // Explicitly alert the user if init fails, so we know why it's not working
    alert("Auth0 Initialization Failed: " + (err.message || err));
    showError("Authentication Initialization Failed: " + err.message);
  }
}

// -----------------------------------
// Process Login: Fetch token + Identify user
// -----------------------------------
async function processLogin() {
  try {
    // USE ID TOKEN INSTEAD OF ACCESS TOKEN (Because custom Audience is not configured in Auth0)
    const claims = await auth0Client.getIdTokenClaims();
    const token = claims.__raw; // The actual JWT string

    // Fallback to access token if ID token is missing (rare)
    // const token = await auth0Client.getTokenSilently(); 

    localStorage.setItem("tinko_access_token", token);

    const res = await fetch(PROFILE_URL, {
      method: "GET",
      headers: {
        Authorization: "Bearer " + token
      }
    });

    if (res.ok) {
      // Dynamic path handling to support subdirectories
      const path = window.location.pathname.substring(0, window.location.pathname.lastIndexOf('/'));
      window.location.href = path + "/dashboard/index.html";   // Existing merchant
    } else if (res.status === 404) {
      const path = window.location.pathname.substring(0, window.location.pathname.lastIndexOf('/'));
      window.location.href = path + "/dashboard/onboarding.html"; // New merchant
    } else {
      const path = window.location.pathname.substring(0, window.location.pathname.lastIndexOf('/'));
      window.location.href = path + "/dashboard/index.html";
    }
  } catch (err) {
    console.error("LOGIN FLOW ERROR:", err);
    alert("Login Flow Error: " + err.message);
    showError("Could not complete login.");
  }
}

// -----------------------------------
// Logic: Custom Intent (Signup vs Login)
// -----------------------------------
const urlParams = new URLSearchParams(window.location.search);
const intent = urlParams.get('intent');

if (intent === 'signup') {
  const title = document.getElementById('pageTitle');
  const sub = document.getElementById('pageSubtitle');
  const btn = document.getElementById('loginBtnText');

  if (title) title.innerText = "Create your account";
  if (sub) sub.innerText = "Start recovering lost revenue in minutes.";
  if (btn) btn.innerText = "Sign up with Tinko ID";
}

// -----------------------------------
// Login Button Handler
// -----------------------------------
async function startLogin() {
  try {
    if (!auth0Client) {
      alert("Auth0 Config Error: Client not initialized yet. Please reload.");
      return;
    }

    const options = {};
    if (intent === 'signup') {
      options.screen_hint = 'signup';
    }

    await auth0Client.loginWithPopup(options);
    const isLoggedIn = await auth0Client.isAuthenticated();
    if (isLoggedIn) {
      await processLogin();
    }
  } catch (err) {
    console.error("Login Error:", err);
    alert("Login Failed: " + (err.message || err.error_description || JSON.stringify(err)));
    showError("Login failed.");
  }
}

// -----------------------------------
// Helper: Display Error
// -----------------------------------
function showError(msg) {
  const box = document.getElementById("errorBox");
  if (box) {
    box.textContent = msg;
    box.style.display = "block";
  }
}

// -----------------------------------
// Attach Events
// -----------------------------------
document.getElementById("loginBtn").addEventListener("click", startLogin);

// Start Auth0
initAuth();
