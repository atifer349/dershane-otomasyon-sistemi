import { apiClient } from "./apiClient";

function queryStringOlustur(params = {}) {
  const queryParams = new URLSearchParams();

  Object.entries(params).forEach(([key, value]) => {
    if (value !== "" && value !== null && value !== undefined) {
      queryParams.append(key, value);
    }
  });

  const queryString = queryParams.toString();

  return queryString ? `?${queryString}` : "";
}

export function listele(endpoint, filtreler = {}) {
  return apiClient(`${endpoint}/${queryStringOlustur(filtreler)}`);
}

export function detayGetir(endpoint, id) {
  return apiClient(`${endpoint}/${id}`);
}

export function ekle(endpoint, data) {
  return apiClient(`${endpoint}/`, {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export function guncelle(endpoint, id, data) {
  return apiClient(`${endpoint}/${id}`, {
    method: "PUT",
    body: JSON.stringify(data),
  });
}

export function sil(endpoint, id) {
  return apiClient(`${endpoint}/${id}`, {
    method: "DELETE",
  });
}

export function ozelGetir(endpoint, filtreler = {}) {
  return apiClient(`${endpoint}${queryStringOlustur(filtreler)}`);
}