
"use strict";

/* =====================================
   AI CAREER INTELLIGENCE AGENT
   Dashboard JavaScript
===================================== */

const Dashboard = {

    init() {
        this.initializeAssistantSuggestions();
        this.initializeQuickActions();
        this.initializeSearch();
        this.initializeNotifications();

        console.log("Dashboard Initialized 🚀");
    },

    // AI Assistant suggestion buttons
    initializeAssistantSuggestions() {
        const suggestions = document.querySelectorAll(
            ".suggestion-btn"
        );

        suggestions.forEach((button) => {
            button.addEventListener("click", () => {

                const message = button.textContent.trim();

                this.handleAssistantMessage(message);

            });
        });
    },

    // Handle assistant messages
    handleAssistantMessage(message) {

        if (window.CareerAI) {
            window.CareerAI.showToast(
                `You selected: ${message}`,
                "info"
            );
        }

        console.log("Assistant Suggestion:", message);

        /*
           Later:
           Connect this function with
           FastAPI Main Career Agent.
        */
    },

    // Quick action buttons
    initializeQuickActions() {
        const quickActions = document.querySelectorAll(
            ".quick-action"
        );

        quickActions.forEach((action) => {

            action.addEventListener("click", () => {

                const link = action.getAttribute("data-link");

                if (link) {
                    window.location.href = link;
                    return;
                }

                const actionLink = action.querySelector("a");

                if (actionLink) {
                    window.location.href = actionLink.href;
                    return;
                }

                const actionName = action.textContent.trim();

                if (window.CareerAI) {
                    window.CareerAI.showToast(
                        `${actionName} selected`,
                        "info"
                    );
                }

            });

        });
    },

    // Dashboard search
    initializeSearch() {
        const searchInput = document.querySelector(
            ".search-box input"
        );

        if (!searchInput) return;

        searchInput.addEventListener("keydown", (event) => {

            if (event.key !== "Enter") return;

            const query = searchInput.value.trim().toLowerCase();

            if (!query) return;

            const pages = [
                {
                    keywords: ["resume", "cv"],
                    url: "pages/resume.html"
                },
                {
                    keywords: ["skill", "gap"],
                    url: "pages/skill-gap.html"
                },
                {
                    keywords: ["job", "jobs", "matching"],
                    url: "pages/jobs.html"
                },
                {
                    keywords: ["interview"],
                    url: "pages/interview.html"
                },
                {
                    keywords: ["roadmap", "career path"],
                    url: "pages/roadmap.html"
                },
                {
                    keywords: ["application", "tracker"],
                    url: "pages/applications.html"
                }
            ];

            const matchedPage = pages.find((page) =>
                page.keywords.some((keyword) =>
                    query.includes(keyword)
                )
            );

            if (matchedPage) {
                window.location.href = matchedPage.url;
            } else if (window.CareerAI) {
                window.CareerAI.showToast(
                    "No matching dashboard page found.",
                    "warning"
                );
            }

        });
    },

    // Notification button
    initializeNotifications() {
        const notificationButton = document.querySelector(
            ".notification-btn"
        );

        if (!notificationButton) return;

        notificationButton.addEventListener("click", () => {

            if (window.CareerAI) {
                window.CareerAI.showToast(
                    "Notifications feature will be connected soon.",
                    "info"
                );
            }

        });
    },

    // Update dashboard statistics
    updateStats(stats = {}) {

        const statElements = {
            applications: document.querySelector(
                "[data-stat='applications']"
            ),

            interviews: document.querySelector(
                "[data-stat='interviews']"
            ),

            skills: document.querySelector(
                "[data-stat='skills']"
            ),

            matches: document.querySelector(
                "[data-stat='matches']"
            )
        };

        Object.keys(statElements).forEach((key) => {

            const element = statElements[key];

            if (element && stats[key] !== undefined) {
                element.textContent = stats[key];
            }

        });

    }

};


// Initialize dashboard after HTML loads
document.addEventListener("DOMContentLoaded", () => {
    Dashboard.init();
});


// Make dashboard functions globally accessible
window.Dashboard = Dashboard;
