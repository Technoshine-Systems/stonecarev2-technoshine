export type BotpressMessage = {
  id: string;
  direction: "incoming" | "outgoing";
  type: string;
  payload?: unknown;
};

export type BotpressConversation = {
  messages: () => BotpressMessage[];
  on: {
    (event: "message", callback: (message: BotpressMessage) => void): () => void;
    (event: "typing", callback: (typing: { value: boolean }) => void): () => void;
    (event: "error", callback: (error: unknown) => void): () => void;
  };
  sendText: (text: string) => string;
  sendFeedback: (messageId: string, value: number) => void;
  whenReady: () => Promise<void>;
  close: () => void;
};

export type BotpressWebchatConfig = {
  welcomeMessage?: string;
  starters?: Array<string | { title?: string }>;
};

export type BotpressClient = {
  conversation: () => Promise<BotpressConversation>;
  dispose: () => void;
};

type BotpressRuntime = {
  createClient: (options: {
    baseUrl: string;
    botId: string;
    storage: "sessionStorage";
    trackNavigation: false;
  }) => BotpressClient;
};

declare global {
  interface Window {
    VdkEdge?: BotpressRuntime;
  }
}

const BOTPRESS_BASE_URL = (
  import.meta.env.VITE_BOTPRESS_BASE_URL?.trim() ||
  "https://vdk-viber-runtime-prod.bot.botpress.host"
).replace(/\/+$/, "");
const BOTPRESS_BOT_ID =
  import.meta.env.VITE_BOTPRESS_BOT_ID?.trim() ||
  "ecc1df30-8785-46fd-ac3d-01a1a26985f1";

let runtimePromise: Promise<BotpressRuntime> | undefined;

function loadRuntime(): Promise<BotpressRuntime> {
  if (window.VdkEdge) return Promise.resolve(window.VdkEdge);
  if (runtimePromise) return runtimePromise;

  runtimePromise = new Promise<BotpressRuntime>((resolve, reject) => {
    const script = document.createElement("script");
    script.src = `${BOTPRESS_BASE_URL}/edge/webchat.js`;
    script.async = true;
    script.dataset.technoshineBotpress = "true";
    script.onload = () => {
      if (window.VdkEdge) {
        resolve(window.VdkEdge);
      } else {
        script.remove();
        reject(new Error("Botpress loaded without its Edge client API."));
      }
    };
    script.onerror = () => {
      script.remove();
      reject(new Error("Could not load the Botpress client."));
    };
    document.head.appendChild(script);
  }).catch((error: unknown) => {
    runtimePromise = undefined;
    throw error;
  });

  return runtimePromise;
}

async function loadWebchatConfig(): Promise<BotpressWebchatConfig> {
  const response = await fetch(
    `${BOTPRESS_BASE_URL}/edge/bots/${encodeURIComponent(BOTPRESS_BOT_ID)}/config`,
  );
  if (!response.ok) {
    throw new Error(`Could not load Botpress configuration (${response.status}).`);
  }

  const result = (await response.json()) as {
    webchat?: BotpressWebchatConfig;
  };
  if (!result.webchat) {
    throw new Error("Botpress returned an invalid Webchat configuration.");
  }
  return result.webchat;
}

export async function connectToBotpress(): Promise<{
  client: BotpressClient;
  conversation: BotpressConversation;
  config: BotpressWebchatConfig;
}> {
  const [runtime, config] = await Promise.all([
    loadRuntime(),
    loadWebchatConfig(),
  ]);
  const client = runtime.createClient({
    baseUrl: BOTPRESS_BASE_URL,
    botId: BOTPRESS_BOT_ID,
    storage: "sessionStorage",
    trackNavigation: false,
  });

  try {
    const conversation = await client.conversation();
    return { client, conversation, config };
  } catch (error) {
    client.dispose();
    throw error;
  }
}
