import { type FormEvent, useEffect, useRef, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import {
  ArrowRight,
  LoaderCircle,
  Mail,
  MessageCircle,
  Phone,
  Send,
  ThumbsDown,
  ThumbsUp,
  X,
} from "lucide-react";
import {
  connectToBotpress,
  type BotpressClient,
  type BotpressConversation,
  type BotpressMessage,
} from "@/lib/botpress-edge";

type Suggestion = {
  label: string;
  text: string;
};

type ChatMessage = {
  id: number;
  role: "user" | "assistant";
  text: string;
  link?: string | null;
  answered?: boolean;
  rating?: number;
  botpressMessageId?: string;
};

type InquiryValues = {
  name: string;
  email: string;
  phone: string;
  service: string;
  details: string;
  consent: boolean;
};

const emptyInquiry: InquiryValues = {
  name: "",
  email: "",
  phone: "",
  service: "",
  details: "",
  consent: false,
};

function getMessageText(message: BotpressMessage) {
  if (!message.payload || typeof message.payload !== "object") return null;
  const payload = message.payload as { text?: unknown; content?: unknown };
  if (message.type === "text" && typeof payload.text === "string") {
    return payload.text;
  }
  if (message.type === "markdown" && typeof payload.content === "string") {
    return payload.content;
  }
  return null;
}

function getInquiryAction(text: string) {
  const match = text.match(/^\s*\[\[TECHNOSHINE_(INQUIRY|QUOTE)\]\]\s*/i);
  if (!match) return { text, inquiryType: null };
  return {
    text: text.slice(match[0].length),
    inquiryType: match[1].toUpperCase() === "QUOTE" ? "quote" : "inquiry",
  } as const;
}

function safeLink(link: string) {
  if (
    link.startsWith("#") ||
    (link.startsWith("/") && !link.startsWith("//"))
  ) {
    return link;
  }
  if (link.startsWith("mailto:")) return link;

  try {
    const url = new URL(link);
    return url.protocol === "https:" || url.protocol === "http:" ? url.href : null;
  } catch {
    return null;
  }
}

export function AIWidget() {
  const [isOpen, setIsOpen] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [isSending, setIsSending] = useState(false);
  const [feedbackMessageId, setFeedbackMessageId] = useState<number | null>(null);
  const [hasStarted, setHasStarted] = useState(false);
  const [messageText, setMessageText] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [suggestions, setSuggestions] = useState<Suggestion[]>([]);
  const [error, setError] = useState("");
  const [inquiryType, setInquiryType] = useState<"inquiry" | "quote" | null>(null);
  const [inquiry, setInquiry] = useState<InquiryValues>(emptyInquiry);
  const [inquiryErrors, setInquiryErrors] = useState<Record<string, string>>({});
  const messagesRef = useRef<HTMLDivElement>(null);
  const nextMessageId = useRef(0);
  const botpressClient = useRef<BotpressClient | null>(null);
  const conversation = useRef<BotpressConversation | null>(null);
  const remoteMessageIds = useRef(new Set<string>());
  const pendingOutgoingMessages = useRef<Array<{ text: string }>>([]);
  const unsubscribe = useRef<Array<() => void>>([]);
  const responseTimeout = useRef<number | null>(null);

  useEffect(
    () => () => {
      unsubscribe.current.forEach((removeListener) => removeListener());
      conversation.current?.close();
      botpressClient.current?.dispose();
      if (responseTimeout.current !== null) {
        window.clearTimeout(responseTimeout.current);
      }
    },
    [],
  );

  useEffect(() => {
    if (messagesRef.current) {
      messagesRef.current.scrollTop = messagesRef.current.scrollHeight;
    }
  }, [messages, isLoading, inquiryType]);

  const addMessage = (
    role: ChatMessage["role"],
    text: string,
    link?: string | null,
    answered?: boolean,
    botpressMessageId?: string,
  ) => {
    setMessages((current) => [
      ...current,
      {
        id: nextMessageId.current++,
        role,
        text,
        link,
        answered,
        botpressMessageId,
      },
    ]);
  };

  const clearResponseTimeout = () => {
    if (responseTimeout.current === null) return;
    window.clearTimeout(responseTimeout.current);
    responseTimeout.current = null;
  };

  const startResponseTimeout = (
    timeoutMessage: string,
    pendingMessage: { text: string },
  ) => {
    clearResponseTimeout();
    responseTimeout.current = window.setTimeout(() => {
      responseTimeout.current = null;
      const pendingIndex = pendingOutgoingMessages.current.indexOf(pendingMessage);
      if (pendingIndex >= 0) {
        pendingOutgoingMessages.current.splice(pendingIndex, 1);
      }
      setIsSending(false);
      setError(timeoutMessage);
    }, 30000);
  };

  const sendToBotpress = (
    text: string,
    visibleText: string,
    timeoutMessage: string,
  ) => {
    if (!conversation.current) {
      throw new Error("The Botpress connection is not ready.");
    }

    const pendingMessage = { text };
    pendingOutgoingMessages.current.push(pendingMessage);
    try {
      const messageId = conversation.current.sendText(text);
      remoteMessageIds.current.add(messageId);
      addMessage("user", visibleText, undefined, undefined, messageId);
      startResponseTimeout(timeoutMessage, pendingMessage);
    } catch (sendError) {
      const pendingIndex = pendingOutgoingMessages.current.indexOf(pendingMessage);
      if (pendingIndex >= 0) {
        pendingOutgoingMessages.current.splice(pendingIndex, 1);
      }
      throw sendError;
    }
  };

  const handleBotpressMessage = (message: BotpressMessage) => {
    const text = getMessageText(message);
    if (message.direction === "incoming" && text) {
      const pendingIndex = pendingOutgoingMessages.current.findIndex(
        (pending) => pending.text === text,
      );
      if (pendingIndex >= 0) {
        pendingOutgoingMessages.current.splice(pendingIndex, 1);
        remoteMessageIds.current.add(message.id);
        return;
      }
    }
    if (remoteMessageIds.current.has(message.id)) return;
    remoteMessageIds.current.add(message.id);

    if (!text) {
      setError(`Botpress returned an unsupported message type: ${message.type}.`);
      if (message.direction === "outgoing") {
        setIsSending(false);
        clearResponseTimeout();
        pendingOutgoingMessages.current = [];
      }
      return;
    }

    if (message.direction === "incoming") {
      addMessage("user", text, undefined, undefined, message.id);
      return;
    }

    pendingOutgoingMessages.current = [];
    const action = getInquiryAction(text);
    if (!action.text.trim() && !action.inquiryType) {
      setError("Botpress returned an empty response.");
      setIsSending(false);
      clearResponseTimeout();
      return;
    }

    if (action.inquiryType) setInquiryType(action.inquiryType);
    if (action.text.trim()) {
      addMessage("assistant", action.text, undefined, true, message.id);
    }
    setIsSending(false);
    clearResponseTimeout();
  };

  const openWidget = async () => {
    setIsOpen(true);
    if (hasStarted) return;

    setHasStarted(true);
    setIsLoading(true);
    setError("");

    try {
      const connection = await connectToBotpress();
      botpressClient.current = connection.client;
      conversation.current = connection.conversation;
      unsubscribe.current = [
        connection.conversation.on("message", handleBotpressMessage),
        connection.conversation.on("typing", ({ value }) => {
          if (value) setIsSending(true);
        }),
        connection.conversation.on("error", (connectionError) => {
          clearResponseTimeout();
          setError(
            connectionError instanceof Error
              ? connectionError.message
              : "The Botpress connection returned an error.",
          );
          setIsLoading(false);
          setIsSending(false);
        }),
      ];

      connection.conversation.messages().forEach(handleBotpressMessage);
      await connection.conversation.whenReady();
      if (
        connection.conversation.messages().length === 0 &&
        connection.config.welcomeMessage
      ) {
        addMessage("assistant", connection.config.welcomeMessage);
      }
      setSuggestions(
        (connection.config.starters ?? []).flatMap((starter) => {
          const text = typeof starter === "string" ? starter : starter.title;
          return text ? [{ label: text, text }] : [];
        }),
      );
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Could not connect to Botpress.",
      );
      unsubscribe.current.forEach((removeListener) => removeListener());
      unsubscribe.current = [];
      conversation.current?.close();
      conversation.current = null;
      botpressClient.current?.dispose();
      botpressClient.current = null;
      setHasStarted(false);
    } finally {
      setIsLoading(false);
    }
  };

  const sendMessage = async (value: string) => {
    const message = value.trim();
    if (!message || isSending) return;

    setMessageText("");
    setSuggestions([]);
    setInquiryType(null);
    setInquiryErrors({});
    setError("");
    setIsSending(true);

    try {
      sendToBotpress(message, message, "Botpress did not respond. Please try again.");
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Could not send your message. Please try again.",
      );
      setIsSending(false);
    } finally {
      setMessageText("");
    }
  };

  const submitInquiry = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setInquiryErrors({});
    setError("");

    const errors: Record<string, string> = {};
    if (inquiry.name.trim().length < 2) {
      errors.name = "Please enter your name.";
    }
    if (inquiry.phone.trim() && inquiry.phone.replace(/\D/g, "").length < 7) {
      errors.phone = "Please enter a valid phone number.";
    }
    if (!inquiry.email.trim() && !inquiry.phone.trim()) {
      errors.contact = "Please provide an email address or phone number.";
    }
    if (inquiry.details.trim().length < 10) {
      errors.details = "Please provide at least 10 characters of project details.";
    }
    if (!inquiry.consent) {
      errors.consent = "Please agree to the privacy notice before submitting.";
    }
    if (Object.keys(errors).length > 0) {
      setInquiryErrors(errors);
      return;
    }

    const isQuote = inquiryType === "quote";
    const request = `TECHNOSHINE_INQUIRY:${JSON.stringify({
      ...inquiry,
      is_quote: isQuote,
    })}`;

    try {
      sendToBotpress(
        request,
        isQuote ? "Quotation request details sent." : "Inquiry details sent.",
        "Botpress did not respond to the inquiry. Please contact us directly.",
      );
      setInquiryType(null);
      setInquiry(emptyInquiry);
      setIsSending(true);
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Could not submit your request. Please try again.",
      );
    }
  };

  const updateInquiry = <K extends keyof InquiryValues>(
    key: K,
    value: InquiryValues[K],
  ) => {
    setInquiry((current) => ({ ...current, [key]: value }));
  };

  const sendFeedback = async (messageId: number, rating: 0 | 1) => {
    if (feedbackMessageId !== null) return;
    setFeedbackMessageId(messageId);
    setError("");
    try {
      const message = messages.find((item) => item.id === messageId);
      if (!message?.botpressMessageId || !conversation.current) {
        throw new Error("This answer is no longer available for feedback.");
      }
      conversation.current.sendFeedback(message.botpressMessageId, rating ? 1 : -1);
      setMessages((current) =>
        current.map((message) =>
          message.id === messageId ? { ...message, rating } : message,
        ),
      );
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Could not submit feedback.",
      );
    } finally {
      setFeedbackMessageId(null);
    }
  };

  return (
    <div className="fixed bottom-8 right-4 z-[60] sm:right-8">
      <AnimatePresence>
        {isOpen && (
          <motion.section
            initial={{ opacity: 0, y: 12, scale: 0.96 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 8, scale: 0.96 }}
            transition={{ duration: 0.18 }}
            role="dialog"
            aria-label="Chat with Technoshine"
            className="absolute bottom-16 right-0 flex h-[min(38rem,calc(100dvh_-_7rem))] w-[min(23rem,calc(100vw_-_2rem))] flex-col overflow-hidden rounded-2xl border border-border bg-background text-foreground shadow-2xl"
          >
            <header className="flex items-center justify-between bg-neutral-950 p-4 text-white">
              <div>
                <p className="font-mono text-xs uppercase tracking-[0.18em] text-primary">
                  Technoshine Support
                </p>
                <h2 className="mt-1 text-lg">Product assistant</h2>
              </div>
              <button
                type="button"
                onClick={() => setIsOpen(false)}
                className="rounded-full p-2 text-white/70 transition-colors hover:bg-white/10 hover:text-white focus-visible:outline focus-visible:outline-2 focus-visible:outline-primary"
                aria-label="Close chat"
              >
                <X className="h-5 w-5" />
              </button>
            </header>

            <div
              ref={messagesRef}
              className="flex-1 space-y-3 overflow-y-auto p-4"
              aria-live="polite"
              aria-relevant="additions text"
            >
              {messages.map((message) => {
                const link = message.link ? safeLink(message.link) : null;
                return (
                  <div
                    key={message.id}
                    className={`max-w-[88%] whitespace-pre-wrap break-words rounded-2xl px-3 py-2 text-sm ${
                      message.role === "user"
                        ? "ml-auto rounded-br-sm bg-primary text-white"
                        : "rounded-bl-sm bg-muted text-foreground"
                    }`}
                  >
                    {message.text}
                    {link && (
                      <a
                        href={link}
                        target={link.startsWith("http") ? "_blank" : undefined}
                        rel={link.startsWith("http") ? "noreferrer" : undefined}
                        className="mt-2 block font-semibold underline underline-offset-2"
                      >
                        {link.startsWith("mailto:") ? "Email Technoshine" : "Learn more"}
                      </a>
                    )}
                    {message.answered && (
                      <div className="mt-2 flex items-center gap-2 text-xs">
                        {message.rating === undefined ? (
                          <>
                            <span>Helpful?</span>
                            <button
                              type="button"
                              disabled={feedbackMessageId !== null}
                              onClick={() => void sendFeedback(message.id, 1)}
                              aria-label="This answer was helpful"
                              className="rounded p-1 hover:bg-background disabled:opacity-50"
                            >
                              <ThumbsUp className="h-4 w-4" />
                            </button>
                            <button
                              type="button"
                              disabled={feedbackMessageId !== null}
                              onClick={() => void sendFeedback(message.id, 0)}
                              aria-label="This answer was not helpful"
                              className="rounded p-1 hover:bg-background disabled:opacity-50"
                            >
                              <ThumbsDown className="h-4 w-4" />
                            </button>
                          </>
                        ) : (
                          <span>Thanks for your feedback!</span>
                        )}
                      </div>
                    )}
                  </div>
                );
              })}

              {isLoading && (
                <div className="flex items-center gap-2 text-sm text-muted-foreground">
                  <LoaderCircle className="h-4 w-4 animate-spin" />
                  Connecting to Technoshine…
                </div>
              )}

              {suggestions.length > 0 && !isSending && (
                <div className="flex flex-wrap gap-2">
                  {suggestions.map((suggestion) => (
                    <button
                      key={`${suggestion.label}-${suggestion.text}`}
                      type="button"
                      onClick={() => void sendMessage(suggestion.text)}
                      className="rounded-full border border-primary px-3 py-1.5 text-left text-xs text-primary transition-colors hover:bg-primary hover:text-white"
                    >
                      {suggestion.label}
                    </button>
                  ))}
                </div>
              )}

              {isSending && (
                <div className="flex items-center gap-2 text-sm text-muted-foreground">
                  <LoaderCircle className="h-4 w-4 animate-spin" />
                  Working on that…
                </div>
              )}

              {inquiryType && (
                <form
                  onSubmit={submitInquiry}
                  className="space-y-3 rounded-xl border border-border bg-card p-3"
                >
                  <h3 className="text-sm font-bold">
                    {inquiryType === "quote"
                      ? "Request a quotation"
                      : "Talk to our team"}
                  </h3>
                  <label className="block text-xs">
                    Name *
                    <input
                      required
                      minLength={2}
                      maxLength={100}
                      autoComplete="name"
                      value={inquiry.name}
                      onChange={(event) => updateInquiry("name", event.target.value)}
                      className="mt-1 w-full rounded-md border border-border bg-background px-3 py-2 text-sm"
                    />
                    {inquiryErrors.name && (
                      <span className="text-destructive">{inquiryErrors.name}</span>
                    )}
                  </label>
                  <label className="block text-xs">
                    Email
                    <input
                      type="email"
                      maxLength={254}
                      autoComplete="email"
                      value={inquiry.email}
                      onChange={(event) => updateInquiry("email", event.target.value)}
                      className="mt-1 w-full rounded-md border border-border bg-background px-3 py-2 text-sm"
                    />
                    {inquiryErrors.email && (
                      <span className="text-destructive">{inquiryErrors.email}</span>
                    )}
                  </label>
                  <label className="block text-xs">
                    Phone
                    <input
                      type="tel"
                      maxLength={25}
                      autoComplete="tel"
                      value={inquiry.phone}
                      onChange={(event) => updateInquiry("phone", event.target.value)}
                      className="mt-1 w-full rounded-md border border-border bg-background px-3 py-2 text-sm"
                    />
                    {inquiryErrors.phone && (
                      <span className="text-destructive">{inquiryErrors.phone}</span>
                    )}
                    {inquiryErrors.contact && (
                      <span className="text-destructive">{inquiryErrors.contact}</span>
                    )}
                  </label>
                  <label className="block text-xs">
                    Product or service
                    <input
                      maxLength={100}
                      value={inquiry.service}
                      onChange={(event) => updateInquiry("service", event.target.value)}
                      className="mt-1 w-full rounded-md border border-border bg-background px-3 py-2 text-sm"
                    />
                  </label>
                  <label className="block text-xs">
                    Project details *
                    <textarea
                      required
                      minLength={10}
                      maxLength={2000}
                      rows={3}
                      value={inquiry.details}
                      onChange={(event) => updateInquiry("details", event.target.value)}
                      className="mt-1 w-full resize-y rounded-md border border-border bg-background px-3 py-2 text-sm"
                    />
                    {inquiryErrors.details && (
                      <span className="text-destructive">{inquiryErrors.details}</span>
                    )}
                  </label>
                  <label className="flex items-start gap-2 text-xs text-muted-foreground">
                    <input
                      type="checkbox"
                      required
                      checked={inquiry.consent}
                      onChange={(event) => updateInquiry("consent", event.target.checked)}
                      className="mt-0.5"
                    />
                    <span>
                      I agree that Technoshine may use these details to respond to my
                      request.{" "}
                      <a
                        href="/privacy-policy"
                        target="_blank"
                        rel="noreferrer"
                        className="underline"
                      >
                        Privacy notice
                      </a>
                      {inquiryErrors.consent && (
                        <span className="block text-destructive">
                          {inquiryErrors.consent}
                        </span>
                      )}
                    </span>
                  </label>
                  <div className="flex gap-2">
                    <button
                      type="submit"
                      disabled={isSending}
                      className="inline-flex flex-1 items-center justify-center gap-2 rounded-lg bg-primary px-3 py-2 text-sm font-bold text-white disabled:opacity-60"
                    >
                      <Send className="h-4 w-4" />
                      Send request
                    </button>
                    <button
                      type="button"
                      onClick={() => setInquiryType(null)}
                      className="rounded-lg border border-border px-3 py-2 text-sm"
                    >
                      Cancel
                    </button>
                  </div>
                </form>
              )}

              {error && (
                <div className="rounded-lg border border-destructive/30 bg-destructive/5 p-3 text-sm text-destructive">
                  {error}
                  {!hasStarted && (
                    <button
                      type="button"
                      onClick={() => void openWidget()}
                      className="ml-2 inline-flex items-center gap-1 font-semibold underline"
                    >
                      Retry <ArrowRight className="h-3 w-3" />
                    </button>
                  )}
                </div>
              )}
            </div>

            <form
              onSubmit={(event) => {
                event.preventDefault();
                void sendMessage(messageText);
              }}
              className="flex items-center gap-2 border-t border-border bg-background p-3"
            >
              <input
                value={messageText}
                onChange={(event) => setMessageText(event.target.value)}
                maxLength={500}
                disabled={!hasStarted || isSending || Boolean(inquiryType)}
                placeholder="Ask about products or services…"
                aria-label="Your message"
                className="min-w-0 flex-1 rounded-full border border-border bg-card px-4 py-2.5 text-sm outline-none focus:border-primary disabled:opacity-60"
              />
              <button
                type="submit"
                disabled={!hasStarted || isSending || !messageText.trim() || Boolean(inquiryType)}
                aria-label="Send message"
                className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-primary text-white disabled:opacity-50"
              >
                <Send className="h-4 w-4" />
              </button>
            </form>
            <div className="flex items-center justify-center gap-3 border-t border-border px-3 py-2 text-xs text-muted-foreground">
              <a href="tel:+639178241220" className="inline-flex items-center gap-1 hover:text-primary">
                <Phone className="h-3 w-3" /> Call
              </a>
              <a href="mailto:contactus@technoshineph.com" className="inline-flex items-center gap-1 hover:text-primary">
                <Mail className="h-3 w-3" /> Email
              </a>
            </div>
          </motion.section>
        )}
      </AnimatePresence>

      <motion.button
        type="button"
        whileHover={{ scale: 1.06 }}
        whileTap={{ scale: 0.96 }}
        onClick={() => (isOpen ? setIsOpen(false) : void openWidget())}
        className="flex h-12 w-12 items-center justify-center rounded-full border-2 border-white bg-primary text-white shadow-[0_0_20px_rgba(255,107,0,0.4)] transition-colors hover:bg-neutral-950 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
        aria-label={isOpen ? "Close support chat" : "Open support chat"}
        aria-expanded={isOpen}
        aria-haspopup="dialog"
      >
        {isOpen ? <X className="h-5 w-5" /> : <MessageCircle className="h-5 w-5" />}
      </motion.button>
    </div>
  );
}
