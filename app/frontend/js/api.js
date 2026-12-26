"use strict";

/* =====================================
   AI CAREER INTELLIGENCE AGENT
   API Configuration & Services
===================================== */

const API_CONFIG = {
    BASE_URL: window.location.port === "8000" ? "" : "http://127.0.0.1:8000",
    API_VERSION: "/api/v1",
    TIMEOUT: 30000,
    TOKEN_KEY: "access_token"
};

const AuthStorage = {
    getToken() {
        return localStorage.getItem(API_CONFIG.TOKEN_KEY) || "";
    },
    setToken(token) {
        if (token) {
            localStorage.setItem(API_CONFIG.TOKEN_KEY, token);
        } else {
            localStorage.removeItem(API_CONFIG.TOKEN_KEY);
        }
    },
    clear() {
        localStorage.removeItem(API_CONFIG.TOKEN_KEY);
    }
};

function formatErrorDetail(detail, status) {
    if (Array.isArray(detail)) {
        return detail.map((item) => item?.msg || JSON.stringify(item)).join(", ");
    }
    if (detail && typeof detail === "object") {
        return JSON.stringify(detail);
    }
    return detail || `API Error: ${status}`;
}

const API = {
    getURL(endpoint) {
        return `${API_CONFIG.BASE_URL}${API_CONFIG.API_VERSION}${endpoint}`;
    },

    async request(endpoint, options = {}) {
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), API_CONFIG.TIMEOUT);

        const isFormData = options.body instanceof FormData;
        const token = AuthStorage.getToken();

        try {
            const response = await fetch(this.getURL(endpoint), {
                ...options,
                signal: controller.signal,
                headers: {
                    ...(isFormData ? {} : { "Content-Type": "application/json" }),
                    ...(token ? { Authorization: `Bearer ${token}` } : {}),
                    ...(options.headers || {})
                }
            });

            const contentType = response.headers.get("content-type") || "";
            const data = contentType.includes("application/json")
                ? await response.json()
                : await response.text();

            if (response.status === 401) {
                AuthStorage.clear();
            }

            if (!response.ok) {
                const message = typeof data === "object"
                    ? formatErrorDetail(data?.detail || data?.message, response.status)
                    : data || `API Error: ${response.status}`;
                throw new Error(message);
            }

            return data;
        } catch (error) {
            if (error.name === "AbortError") {
                throw new Error("Request timed out. Please try again.");
            }
            if (error instanceof TypeError) {
                throw new Error("Unable to connect to backend. Check whether FastAPI is running.");
            }
            throw error;
        } finally {
            clearTimeout(timeoutId);
        }
    },

    get(endpoint) {
        return this.request(endpoint, { method: "GET" });
    },

    post(endpoint, body) {
        return this.request(endpoint, {
            method: "POST",
            body: JSON.stringify(body)
        });
    },

    upload(endpoint, formData) {
        return this.request(endpoint, {
            method: "POST",
            body: formData
        });
    },

    put(endpoint, body) {
        return this.request(endpoint, {
            method: "PUT",
            body: JSON.stringify(body)
        });
    },

    delete(endpoint) {
        return this.request(endpoint, { method: "DELETE" });
    }
};

// =====================================
// FEATURE API SERVICES
// =====================================

const CareerAPI = {
    // Auth
    register(payload) {
        return API.post("/auth/register", payload);
    },

    async login(payload) {
        const data = await API.post("/auth/login", payload);
        if (data?.access_token) {
            AuthStorage.setToken(data.access_token);
        }
        return data;
    },

    logout() {
        AuthStorage.clear();
    },

    // Resume Analyzer
    uploadResume(fileOrFormData) {
        const formData = fileOrFormData instanceof FormData
            ? fileOrFormData
            : (() => {
                const fd = new FormData();
                fd.append("file", fileOrFormData);
                return fd;
            })();
        return API.upload("/resume/upload", formData);
    },

    analyzeResume(filename) {
        return API.post(`/resume/analyze/${encodeURIComponent(filename)}`, {});
    },

    // Skill Gap Analyzer
    analyzeSkillGap(payload) {
        return API.post("/skill-gap/analyze", payload);
    },

    // Job Matching
    matchJobs(payload) {
        return API.post("/job-matching/match", payload);
    },

    // Interview Preparation
    startInterview(payload) {
        return API.post("/interview/start", payload);
    },

    evaluateInterview(payload) {
        return API.post("/interview/evaluate", payload);
    },

    // Career Roadmap
    generateRoadmap(payload) {
        return API.post("/career-roadmap/generate", payload);
    },

    // Application Tracker
    getApplications() {
        return API.get("/applications/");
    },

    createApplication(payload) {
        return API.post("/applications/", payload);
    },

    updateApplication(applicationId, payload) {
        return API.put(`/applications/${applicationId}`, payload);
    },

    deleteApplication(applicationId) {
        return API.delete(`/applications/${applicationId}`);
    },

    // AI Assistant & RAG
    indexKnowledge(filename) {
        return API.post(`/assistant/knowledge/${encodeURIComponent(filename)}`, {});
    },

    chat(payload) {
        return API.post("/assistant/chat", payload);
    }
};

// =====================================
// GLOBAL ERROR HANDLER
// =====================================

function handleAPIError(error) {
    console.error("API Error:", error);

    if (window.CareerAI?.showToast) {
        window.CareerAI.showToast(error.message || "Something went wrong.", "error");
    }
}

window.API = API;
window.AuthStorage = AuthStorage;
window.CareerAPI = CareerAPI;
window.handleAPIError = handleAPIError;

console.log("Career API Services Loaded");
