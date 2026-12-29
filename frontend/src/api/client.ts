import axios from "axios";

const options = {
    baseURL: import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1",
    timeout: 30000,
};

export const sessions = axios.create({
    ...options,
    withCredentials: true,
    headers: { "X-Nyaya-Client": "web" },
});

const api = axios.create(options);
let access = "";
let pending: Promise<void> | undefined;

export function setAccess(token: string) {
    access = token;
}

export function refresh() {
    if (!pending) {
        const original = access;
        pending = sessions.post("auth/refresh/").then(({ data }) => {
            if (access === original) setAccess(data.access);
        }).catch(error => {
            if (access === original && axios.isAxiosError(error) && error.response?.status === 401) {
                setAccess("");
                window.dispatchEvent(new Event("session-expired"));
            }
            throw error;
        }).finally(() => { pending = undefined; });
    }
    return pending;
}

api.interceptors.request.use(config => {
    if (access) config.headers.Authorization = "Bearer " + access;
    return config;
});

api.interceptors.response.use(response => response, async error => {
    const config = error.config;
    if (error.response?.status !== 401 || !access || !config || config.retried) throw error;
    config.retried = true;
    if (config.headers.Authorization === "Bearer " + access) await refresh();
    if (!access) throw error;
    return api.request(config);
});

export default api;
