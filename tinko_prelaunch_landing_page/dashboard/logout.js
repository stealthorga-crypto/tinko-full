// logout.js

console.log("🚪 Logout script loaded");

function logout() {
  console.log("🔐 Logging out user...");
  localStorage.removeItem("tinko_access_token");

  // Auth0 Logout
  const domain = "dev-ukr8ritsk6nfv768.us.auth0.com"; // e.g. dev-xyz.us.auth0.com
  const clientId = "mwXrWjQ75jsqOQLxiTgESqLBhAU4yMS0";
  const returnTo = "https://tinko.in";

  window.location.href = `https://${domain}/v2/logout?client_id=${clientId}&returnTo=${returnTo}`;
}
