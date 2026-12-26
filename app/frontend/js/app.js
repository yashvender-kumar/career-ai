
"use strict";

/* =====================================
   AI CAREER INTELLIGENCE AGENT
   Main Application JavaScript
===================================== */

const CareerAI = {

    // Initialize application
    init() {
        this.initializeIcons();
        this.initializeKeyboardShortcuts();
        this.initializeFooter();
        this.initializeGlobalEvents();
        this.bindAuthUI();
        this.syncAuthState();

        console.log("Career AI Application Initialized 🚀");
    },

    // Initialize Lucide icons
    initializeIcons() {
        if (window.lucide) {
            window.lucide.createIcons();
        }
    },

    // Keyboard shortcuts
    initializeKeyboardShortcuts() {
        document.addEventListener("keydown", (event) => {
            if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
                event.preventDefault();
                const searchInput = document.querySelector(".search-box input");
                if (searchInput) {
                    searchInput.focus();
                }
            }

            if (event.key === "Escape") {
                document.querySelector(".sidebar")?.classList.remove("active");
                document.body.classList.remove("sidebar-open");
                this.closeAuthModal();
            }
        });
    },

    // Update footer year
    initializeFooter() {
        const footerText = document.querySelector(".dashboard-footer p");
        if (footerText) {
            footerText.textContent = footerText.textContent.replace(
                /©\s*\d{4}/,
                `© ${new Date().getFullYear()}`
            );
        }
    },

    // Global events
    initializeGlobalEvents() {
        window.addEventListener("online", () => {
            this.showToast("Internet connection restored.", "success");
        });

        window.addEventListener("offline", () => {
            this.showToast("You are currently offline.", "warning");
        });

        window.addEventListener("unhandledrejection", (event) => {
            const error = event.reason instanceof Error
                ? event.reason
                : new Error(String(event.reason || "Unexpected error"));
            if (window.handleAPIError) {
                window.handleAPIError(error);
            }
        });
    },

    // Auth helpers connected to api.js
    isAuthenticated() {
        return Boolean(window.AuthStorage?.getToken());
    },

    requireAuth() {
        if (!this.isAuthenticated()) {
            this.openAuthModal("login");
            this.showToast("Please sign in first to access protected features.", "warning");
            return false;
        }
        return true;
    },

    logout() {
        window.CareerAPI?.logout();
        this.syncAuthState();
        this.showToast("Logged out.", "info");
    },

    syncAuthState() {
        const loggedIn = this.isAuthenticated();
        document.querySelectorAll("[data-auth-status]").forEach((el) => {
            el.textContent = loggedIn ? "Signed In" : "Sign In";
        });
        document.querySelectorAll("[data-auth-logout]").forEach((el) => {
            el.classList.toggle("hidden", !loggedIn);
        });
    },

    bindAuthUI() {
        document.querySelectorAll("[data-open-auth]").forEach((btn) => {
            btn.addEventListener("click", (e) => {
                e.preventDefault();
                this.openAuthModal(btn.dataset.openAuth || "login");
            });
        });

        document.querySelectorAll("[data-auth-logout]").forEach((btn) => {
            btn.addEventListener("click", (e) => {
                e.preventDefault();
                this.logout();
            });
        });
    },

    openAuthModal(mode = "login") {
        let backdrop = document.getElementById("careerAuthModal");
        if (!backdrop) {
            backdrop = document.createElement("div");
            backdrop.id = "careerAuthModal";
            Object.assign(backdrop.style, {
                position: "fixed",
                inset: "0",
                background: "rgba(5, 8, 20, 0.75)",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                zIndex: "10000",
                padding: "16px"
            });

            backdrop.innerHTML = `
                <div style="width:100%;max-width:380px;background:#14192d;color:#fff;border:1px solid rgba(255,255,255,0.12);border-radius:14px;padding:24px;">
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:16px;">
                        <h3 id="authModalTitle" style="margin:0;font-size:18px;">Sign In</h3>
                        <button type="button" id="authModalClose" style="background:none;border:none;color:#aaa;font-size:20px;cursor:pointer;">&times;</button>
                    </div>
                    <form id="careerAuthForm" style="display:flex;flex-direction:column;gap:12px;">
                        <input id="authFullName" type="text" placeholder="Full Name" style="display:none;padding:10px 12px;border-radius:8px;border:1px solid #334;background:#0d1120;color:#fff;" />
                        <input id="authEmail" type="email" required placeholder="Email" style="padding:10px 12px;border-radius:8px;border:1px solid #334;background:#0d1120;color:#fff;" />
                        <input id="authPassword" type="password" required placeholder="Password" style="padding:10px 12px;border-radius:8px;border:1px solid #334;background:#0d1120;color:#fff;" />
                        <button type="submit" id="authSubmitBtn" style="padding:11px;border-radius:8px;border:none;background:#7c5cff;color:#fff;font-weight:600;cursor:pointer;">Sign In</button>
                    </form>
                    <button type="button" id="authSwitchMode" style="margin-top:12px;background:none;border:none;color:#a78bfa;cursor:pointer;font-size:13px;">
                        Need an account? Register
                    </button>
                </div>
            `;

            document.body.appendChild(backdrop);

            let currentMode = mode;
            const titleEl = backdrop.querySelector("#authModalTitle");
            const nameInput = backdrop.querySelector("#authFullName");
            const submitBtn = backdrop.querySelector("#authSubmitBtn");
            const switchBtn = backdrop.querySelector("#authSwitchMode");
            const form = backdrop.querySelector("#careerAuthForm");

            const applyMode = (nextMode) => {
                currentMode = nextMode;
                const isRegister = currentMode === "register";
                titleEl.textContent = isRegister ? "Create Account" : "Sign In";
                nameInput.style.display = isRegister ? "block" : "none";
                nameInput.required = isRegister;
                submitBtn.textContent = isRegister ? "Register" : "Sign In";
                switchBtn.textContent = isRegister
                    ? "Already have an account? Sign In"
                    : "Need an account? Register";
            };

            applyMode(mode);

            switchBtn.addEventListener("click", () => {
                applyMode(currentMode === "login" ? "register" : "login");
            });

            backdrop.querySelector("#authModalClose").addEventListener("click", () => {
                this.closeAuthModal();
            });

            backdrop.addEventListener("click", (e) => {
                if (e.target === backdrop) {
                    this.closeAuthModal();
                }
            });

            form.addEventListener("submit", async (e) => {
                e.preventDefault();
                const email = backdrop.querySelector("#authEmail").value.trim();
                const password = backdrop.querySelector("#authPassword").value;
                const fullName = nameInput.value.trim();

                submitBtn.disabled = true;
                try {
                    if (currentMode === "register") {
                        await window.CareerAPI.register({
                            full_name: fullName,
                            email,
                            password
                        });
                        await window.CareerAPI.login({ email, password });
                        this.showToast("Account created and signed in.", "success");
                    } else {
                        await window.CareerAPI.login({ email, password });
                        this.showToast("Signed in successfully.", "success");
                    }
                    this.syncAuthState();
                    this.closeAuthModal();
                    window.dispatchEvent(new CustomEvent("careerai:auth-changed", { detail: { authenticated: true } }));
                } catch (err) {
                    window.handleAPIError?.(err);
                } finally {
                    submitBtn.disabled = false;
                }
            });
        }

        backdrop.style.display = "flex";
    },

    closeAuthModal() {
        const backdrop = document.getElementById("careerAuthModal");
        if (backdrop) {
            backdrop.style.display = "none";
        }
    },

    // Toast notification utility
    showToast(message, type = "info") {
        let container = document.querySelector(".toast-container");

        if (!container) {
            container = document.createElement("div");
            container.className = "toast-container";

            Object.assign(container.style, {
                position: "fixed",
                top: "20px",
                right: "20px",
                zIndex: "9999",
                display: "flex",
                flexDirection: "column",
                gap: "10px"
            });

            document.body.appendChild(container);
        }

        const toast = document.createElement("div");
        toast.className = `toast toast-${type}`;
        toast.textContent = message;

        Object.assign(toast.style, {
            padding: "14px 20px",
            borderRadius: "10px",
            background: "#202b40",
            color: "#ffffff",
            fontSize: "14px",
            boxShadow: "0 5px 20px rgba(0,0,0,0.25)",
            maxWidth: "320px"
        });

        container.appendChild(toast);

        setTimeout(() => {
            toast.remove();
            if (container.children.length === 0) {
                container.remove();
            }
        }, 3000);
    }
};


// Run application after HTML loads
document.addEventListener("DOMContentLoaded", () => {
    CareerAI.init();
});


// Make utilities available to other JS files
window.CareerAI = CareerAI;
