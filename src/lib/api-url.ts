const configuredApiBaseUrl = import.meta.env.VITE_API_BASE_URL?.trim().replace(/\/+$/, "");

export function apiUrl(path: string) {
  const normalizedPath = path.replace(/^\/+/, "");
  return configuredApiBaseUrl
    ? `${configuredApiBaseUrl}/${normalizedPath}`
    : `${import.meta.env.BASE_URL}${normalizedPath}`;
}
