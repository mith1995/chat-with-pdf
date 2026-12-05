export default function MessageBubble({ message }) {
  const isUser = message.role === "user";

  const bubbleStyle = isUser
    ? "bg-indigo-600 text-white rounded-br-sm"
    : message.isError
      ? "bg-red-50 text-red-700 ring-1 ring-red-200 rounded-bl-sm"
      : "bg-white text-slate-800 ring-1 ring-slate-200 rounded-bl-sm";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
      <div
        className={`max-w-[80%] rounded-2xl px-4 py-2.5 text-sm leading-relaxed shadow-sm ${bubbleStyle}`}
      >
        <p className="whitespace-pre-wrap break-words">{message.content}</p>

        {!isUser && message.pages?.length > 0 && (
          <p className="mt-2 text-xs text-slate-500">
            Sources: page {message.pages.join(", ")}
          </p>
        )}
      </div>
    </div>
  );
}
