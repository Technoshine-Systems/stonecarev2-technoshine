import { apiUrl } from "@/lib/api-url";

type VisitorEventType = "page_view" | "heartbeat";

const VISITOR_ID_KEY = "technoshine_visitor_id";
const VISIT_ID_KEY = "technoshine_visit_id";

let memoryVisitorId = "";
let memoryVisitId = "";

function createId() {
  if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") {
    return crypto.randomUUID();
  }
  return `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 12)}`;
}

function readId(storageKey: string, storage: Storage | undefined, fallback: string) {
  try {
    const existing = storage?.getItem(storageKey);
    if (existing) return existing;
    const created = createId();
    storage?.setItem(storageKey, created);
    return created;
  } catch {
    return fallback;
  }
}

export function getVisitorId() {
  if (!memoryVisitorId) {
    memoryVisitorId = readId(
      VISITOR_ID_KEY,
      typeof window === "undefined" ? undefined : window.localStorage,
      createId(),
    );
  }
  return memoryVisitorId;
}

export function getVisitId() {
  if (!memoryVisitId) {
    memoryVisitId = readId(
      VISIT_ID_KEY,
      typeof window === "undefined" ? undefined : window.sessionStorage,
      createId(),
    );
  }
  return memoryVisitId;
}

export function sendVisitorEvent(
  eventType: VisitorEventType = "page_view",
  path = typeof window === "undefined" ? "/" : window.location.pathname,
) {
  if (typeof window === "undefined") return;

  const body = JSON.stringify({
    visitor_id: getVisitorId(),
    visit_id: getVisitId(),
    event_type: eventType,
    path: path || "/",
  });

  try {
    void fetch(apiUrl("api/public/visitor-events"), {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
      },
      body,
      credentials: "omit",
      keepalive: true,
    }).catch(() => {});
  } catch {
    // Tracking must never block the public website.
  }
}
