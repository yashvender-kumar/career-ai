"use strict";

/* =====================================
   AI CAREER INTELLIGENCE AGENT
   Navigation JavaScript
===================================== */

const Navigation = {
    _initialized: false,

    init() {
        if (this._initialized) return;
        this._initialized = true;

        this.initializeMobileMenu();
        this.initializeActiveLinks();
        this.initializeNavigationLinks();
        this.initializeAuthControls();

        console.log("Navigation Initialized");
    },

    // Mobile sidebar open/close
    initializeMobileMenu() {
        const sidebar = document.querySelector(".sidebar");
        if (!sidebar) return;

        let menuButton = document.querySelector(".mobile-menu-btn");

        if (!menuButton) {
            menuButton = document.createElement("button");
            menuButton.className = "mobile-menu-btn";
            menuButton.type = "button";
            menuButton.setAttribute("aria-label", "Toggle navigation");
            menuButton.setAttribute("aria-expanded", "false");
            menuButton.innerHTML = '<i data-lucide="menu"></i>';

            const topbar = document.querySelector(".topbar");
            if (topbar) {
                topbar.prepend(menuButton);
            }
        }

        const setSidebarState = (open) => {
            sidebar.classList.toggle("active", open);
            document.body.classList.toggle("sidebar-open", open);
            menuButton.setAttribute("aria-expanded", String(open));
        };

        menuButton.addEventListener("click", (event) => {
            event.stopPropagation();
            setSidebarState(!sidebar.classList.contains("active"));
        });

        document.addEventListener("click", (event) => {
            const clickedInsideSidebar = sidebar.contains(event.target);
            const clickedMenuButton = menuButton.contains(event.target);

            if (window.innerWidth <= 850 && !clickedInsideSidebar && !clickedMenuButton) {
                setSidebarState(false);
            }
        });
    },

    // Highlight active navigation link
    initializeActiveLinks() {
        const cleanPath = window.location.pathname.replace(/\/+$/, "");
        const currentPage = cleanPath.split("/").pop() || "index.html";

        const links = document.querySelectorAll(".nav-link");

        links.forEach((link) => {
            const href = link.getAttribute("href");
            if (!href) return;

            const linkPage = href.split("/").pop() || "index.html";

            if (linkPage === currentPage) {
                link.classList.add("active");
            } else {
                link.classList.remove("active");
            }
        });
    },

    // Handle navigation clicks + optional auth guard
    initializeNavigationLinks() {
        const links = document.querySelectorAll(".nav-link");

        links.forEach((link) => {
            link.addEventListener("click", (event) => {
                if (link.dataset.requiresAuth === "true" && window.CareerAI && !window.CareerAI.requireAuth()) {
                    event.preventDefault();
                    return;
                }

                const sidebar = document.querySelector(".sidebar");
                if (sidebar && window.innerWidth <= 850) {
                    sidebar.classList.remove("active");
                    document.body.classList.remove("sidebar-open");
                }
            });
        });
    },

    // Keep Sign In / Logout controls synced in topbar if present
    initializeAuthControls() {
        const topbar = document.querySelector(".topbar");
        if (!topbar) return;

        let authBtn = topbar.querySelector("[data-nav-auth-btn]");
        if (!authBtn) {
            authBtn = document.createElement("button");
            authBtn.type = "button";
            authBtn.setAttribute("data-nav-auth-btn", "true");
            authBtn.style.cssText = [
                "padding:8px 14px",
                "border-radius:8px",
                "border:1px solid #334155",
                "background:#151f32",
                "color:#e2e8f0",
                "font-size:13px",
                "cursor:pointer"
            ].join(";");

            const notifBtn = topbar.querySelector(".notification-btn");
            if (notifBtn) {
                topbar.insertBefore(authBtn, notifBtn);
            } else {
                topbar.appendChild(authBtn);
            }
        }

        const renderAuthLabel = () => {
            const loggedIn = Boolean(window.AuthStorage?.getToken());
            authBtn.textContent = loggedIn ? "Logout" : "Sign In";
        };

        authBtn.addEventListener("click", () => {
            const loggedIn = Boolean(window.AuthStorage?.getToken());
            if (loggedIn) {
                window.CareerAI?.logout();
                window.dispatchEvent(new CustomEvent("careerai:auth-changed", { detail: { authenticated: false } }));
            } else {
                window.CareerAI?.openAuthModal("login");
            }
            renderAuthLabel();
        });

        window.addEventListener("careerai:auth-changed", renderAuthLabel);
        renderAuthLabel();
    }
};

document.addEventListener("DOMContentLoaded", () => {
    Navigation.init();

    if (window.CareerAI?.initializeIcons) {
        window.CareerAI.initializeIcons();
    }
});

window.Navigation = Navigation;
