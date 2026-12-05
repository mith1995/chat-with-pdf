import { useEffect, useRef } from "react";
import MessageBubble from "./MessageBubble";
import ChatInput from "./ChatInput";

function TypingIndicator() {
  return (
    <div className="flex justify-start">
      <div className="flex items-center gap-1.5 rounded-2xl rounded-bl-sm bg-white px-4 py-3 shadow-sm ring-1 ring-slate-200">
        <span className="h-2 w-2 animate-bounce rounded-full bg-slate-400 [animation-delay:-0.3s]" />
        <span className="h-2 w-2 animate-bounce rounded-full bg-slate-400 [animation-delay:-0.15s]" />
        <span className="h-2 w-2 animate-bounce rounded-full bg-slate-400" />
      </div>
    </div>
  );
}

export default function ChatWindow({
  document,
  messages,
  loadingHistory,
  isAnswering,
  onSend,
}) {
  const bottomRef = useRef(null);

  // Scroll to the newest message
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isAnswering]);

  if (!document) {
    return (
      <div className="flex flex-1 items-center justify-center p-8 text-center">
        <div>
          <p className="text-lg font-medium text-slate-700">
            Select or upload a PDF
          </p>
          <p className="mt-1 text-sm text-slate-500">
            Choose a document from the sidebar to start chatting.
          </p>
        </div>
      </div>
    );
  }

  return (
    <>
      <header className="border-b border-slate-200 bg-white px-6 py-3">
        <h2 className="truncate text-base font-semibold text-slate-900">
          {document.title}
        </h2>
        <p className="text-xs text-slate-500">
          Answers are based only on this document
        </p>
      </header>

      <div className="flex-1 overflow-y-auto px-4 py-6">
        <div className="mx-auto max-w-3xl space-y-4">
          {loadingHistory && (
            <p className="text-center text-sm text-slate-500">
              Loading chat history...
            </p>
          )}

          {!loadingHistory && messages.length === 0 && !isAnswering && (
            <p className="py-10 text-center text-sm text-slate-500">
              No messages yet. Ask your first question below.
            </p>
          )}

          {messages.map((msg) => (
            <MessageBubble key={msg.id} message={msg} />
          ))}

          {isAnswering && <TypingIndicator />}
          <div ref={bottomRef} />
        </div>
      </div>

      <ChatInput disabled={isAnswering} onSend={onSend} />
    </>
  );
}
