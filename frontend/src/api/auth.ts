import { useSyncExternalStore } from "react";
import axios from "axios";
import api, { refresh, sessions, setAccess } from "./client";

interface User {
    id: number;
    email: string;
    fullName: string;
}

let user: User | null = null;
const listeners = new Set<() => void>();

function publish(value: User | null) {
    user = value;
    listeners.forEach(listener => listener());
}

function subscribe(listener: () => void) {
    listeners.add(listener);
    return () => { listeners.delete(listener); };
}

export function useUser() {
    return useSyncExternalStore(subscribe, () => user);
}

window.addEventListener("session-expired", () => publish(null));

export async function restore() {
    try {
        await refresh();
        publish((await api.get<User>("auth/me/")).data);
    } catch {
        setAccess("");
        publish(null);
    }
}

export async function signIn(action: "register" | "login", form: object) {
    const { data } = await sessions.post("auth/" + action + "/", form);
    setAccess(data.access);
    publish(data.user);
}

export async function signOut() {
    await sessions.post("auth/logout/");
    setAccess("");
    publish(null);
}

export function errorMessage(error: unknown) {
    if (axios.isAxiosError(error)) {
        const data = error.response?.data;
        if (data && typeof data === "object" && error.response?.status !== 500) {
            return Object.values(data).flat().join(" ");
        }
    }
    return "Unable to complete your request. Please try again.";
}
