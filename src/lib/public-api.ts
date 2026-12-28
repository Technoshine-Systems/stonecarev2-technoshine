import { apiUrl } from "@/lib/api-url";

type PublicApiEnvelope<T> = {
  data: T;
  description?: string;
  status?: number | string;
  status_text?: string;
};

export class PublicApiError extends Error {
  constructor(
    message: string,
    readonly status?: number,
  ) {
    super(message);
    this.name = "PublicApiError";
  }
}

export function publicAssetUrl(path: string) {
  const value = path.trim();
  if (!value) return "";
  if (/^(https?:|data:|blob:)/i.test(value)) return value;

  const normalizedPath = value.replace(/^\/+/, "");
  if (normalizedPath.startsWith("uploads/")) {
    return apiUrl(normalizedPath);
  }

  const baseUrl = import.meta.env.BASE_URL;
  const basePath = baseUrl.replace(/^\/+|\/+$/g, "");
  const assetPath =
    basePath && (normalizedPath === basePath || normalizedPath.startsWith(`${basePath}/`))
      ? normalizedPath.slice(basePath.length).replace(/^\/+/, "")
      : normalizedPath;

  return `${baseUrl}${assetPath}`;
}

export async function fetchPublicList<T>(resource: string, signal?: AbortSignal): Promise<T[]> {
  let response: Response;

  try {
    response = await fetch(apiUrl(`api/public/${resource}`), {
      method: "GET",
      cache: "no-store",
      credentials: "omit",
      headers: { Accept: "application/json" },
      signal,
    });
  } catch (error) {
    if (error instanceof DOMException && error.name === "AbortError") throw error;
    throw new PublicApiError("Cannot reach the public content API. Check that it is running and accessible.");
  }

  let payload: PublicApiEnvelope<unknown> | null;
  try {
    payload = (await response.json()) as PublicApiEnvelope<unknown>;
  } catch {
    throw new PublicApiError(
      response.ok
        ? "The public content API returned invalid JSON."
        : `The public content API returned HTTP ${response.status} without a valid JSON response.`,
      response.status,
    );
  }

  if (!response.ok) {
    const description = payload?.description || payload?.status_text || response.statusText;
    throw new PublicApiError(
      `Public content request failed (HTTP ${response.status})${description ? `: ${description}` : "."}`,
      response.status,
    );
  }

  if (!payload || !Array.isArray(payload.data)) {
    throw new PublicApiError("The public content API response did not contain a data list.", response.status);
  }

  return payload.data as T[];
}
