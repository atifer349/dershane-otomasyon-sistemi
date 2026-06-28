const API_BASE_URL = "";

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

export async function apiClient(endpoint, options = {}) {
  const token = localStorage.getItem("access_token");

  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };

  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const config = {
    ...options,
    headers,
  };

  const response = await fetch(`${API_BASE_URL}${endpoint}`, config);

  if (!response.ok) {
    let errorMessage = "API isteği sırasında hata oluştu.";

    try {
      const errorData = await response.json();

      if (Array.isArray(errorData.detail)) {
        errorMessage = errorData.detail
          .map((item) => item.msg || JSON.stringify(item))
          .join(", ");
      } else {
        errorMessage = errorData.detail || errorData.message || errorMessage;
      }
    } catch {
      errorMessage = response.statusText || errorMessage;
    }

    if (response.status === 401) {
      localStorage.removeItem("access_token");
      localStorage.removeItem("user");

      throw new ApiError(
        "Oturum süreniz dolmuş olabilir. Lütfen tekrar giriş yapın.",
        401
      );
    }

    if (response.status === 403) {
      throw new ApiError(errorMessage || "Bu işlem için yetkiniz yok.", 403);
    }

    throw new ApiError(errorMessage, response.status);
  }

  if (response.status === 204) {
    return null;
  }

  const contentType = response.headers.get("content-type");

  if (contentType && contentType.includes("application/json")) {
    return response.json();
  }

  return null;
}