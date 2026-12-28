import { useEffect } from "react";
import { useLocation } from "wouter";
import { sendVisitorEvent } from "@/lib/visitor-tracking";

const HEARTBEAT_INTERVAL_MS = 30_000;

function VisitorTracker() {
  const [location] = useLocation();

  useEffect(() => {
    sendVisitorEvent("page_view", window.location.pathname);
  }, [location]);

  useEffect(() => {
    const sendHeartbeat = () => {
      if (document.visibilityState === "visible") {
        sendVisitorEvent("heartbeat", window.location.pathname);
      }
    };

    const interval = window.setInterval(sendHeartbeat, HEARTBEAT_INTERVAL_MS);
    return () => window.clearInterval(interval);
  }, []);

  return null;
}

export default VisitorTracker;
