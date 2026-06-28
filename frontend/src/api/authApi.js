import { apiClient } from "./apiClient";
import { ENDPOINTS } from "./endpoints";

export function loginRequest(loginFormu) {
  return apiClient(ENDPOINTS.authLogin, {
    method: "POST",
    body: JSON.stringify(loginFormu),
  });
}

export function getCurrentUserRequest() {
  return apiClient(ENDPOINTS.authMe);
}