/**
 * API client for backend communication.
 * Handles authentication headers and error responses.
 */

const API_BASE_URL =
    import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1";

interface ApiError {
    detail: string;
}

class ApiClient {
    private baseUrl: string;

    constructor(baseUrl: string) {
        this.baseUrl = baseUrl;
    }

    private getHeaders(includeAuth: boolean = true): HeadersInit {
        const headers: HeadersInit = {
            "Content-Type": "application/json",
        };

        if (includeAuth) {
            const token = localStorage.getItem("access_token");
            if (token) {
                headers["Authorization"] = `Bearer ${token}`;
            }
        }

        return headers;
    }

    private async handleResponse<T>(response: Response): Promise<T> {
        if (!response.ok) {
            const error: ApiError = await response
                .json()
                .catch(() => ({ detail: "An error occurred" }));
            throw new Error(error.detail || `HTTP ${response.status}`);
        }

        const contentType = response.headers.get("content-type");
        if (contentType && contentType.includes("application/json")) {
            return response.json();
        }

        return {} as T;
    }

    async get<T>(endpoint: string, includeAuth: boolean = true): Promise<T> {
        const response = await fetch(`${this.baseUrl}${endpoint}`, {
            method: "GET",
            headers: this.getHeaders(includeAuth),
        });
        return this.handleResponse<T>(response);
    }

    async post<T>(
        endpoint: string,
        data?: unknown,
        includeAuth: boolean = true
    ): Promise<T> {
        const response = await fetch(`${this.baseUrl}${endpoint}`, {
            method: "POST",
            headers: this.getHeaders(includeAuth),
            body: data ? JSON.stringify(data) : undefined,
        });
        return this.handleResponse<T>(response);
    }

    async put<T>(
        endpoint: string,
        data: unknown,
        includeAuth: boolean = true
    ): Promise<T> {
        const response = await fetch(`${this.baseUrl}${endpoint}`, {
            method: "PUT",
            headers: this.getHeaders(includeAuth),
            body: JSON.stringify(data),
        });
        return this.handleResponse<T>(response);
    }

    async patch<T>(
        endpoint: string,
        data: unknown,
        includeAuth: boolean = true
    ): Promise<T> {
        const response = await fetch(`${this.baseUrl}${endpoint}`, {
            method: "PATCH",
            headers: this.getHeaders(includeAuth),
            body: JSON.stringify(data),
        });
        return this.handleResponse<T>(response);
    }

    async delete<T>(endpoint: string, includeAuth: boolean = true): Promise<T> {
        const response = await fetch(`${this.baseUrl}${endpoint}`, {
            method: "DELETE",
            headers: this.getHeaders(includeAuth),
        });
        return this.handleResponse<T>(response);
    }
}

export const api = new ApiClient(API_BASE_URL);
export default api;
