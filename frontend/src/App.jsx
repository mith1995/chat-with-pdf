import { useCallback, useEffect, useRef, useState } from "react";
import { getDocuments, getMessages, sendChat, uploadPdf } from "./api/client";
import Sidebar from "./components/Sidebar";
import ChatWindow from "./components/ChatWindow";

export default function App() {
  const [documents, setDocuments] = useState([]);
  const [selectedId, setSelectedId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [loadingDocs, setLoadingDocs] = useState(true);
  const [loadingHistory, setLoadingHistory] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [pendingDocId, setPendingDocId] = useState(null); // doc waiting for an AI answer
  const [error, setError] = useState("");

  const selectedIdRef = useRef(null);
  useEffect(() => {
    selectedIdRef.current = selectedId;
  }, [selectedId]);

  const selectedDoc = documents.find((d) => d.id === selectedId) || null;
  const isAnswering = pendingDocId !== null && pendingDocId === selectedId;

  // Load the document list once
  useEffect(() => {
    getDocuments()
      .then(setDocuments)
      .catch((err) => setError(err.message))
      .finally(() => setLoadingDocs(false));
  }, []);

  // Load saved chat history whenever a different PDF is selected
  useEffect(() => {
    if (selectedId === null) {
      setMessages([]);
      return;
    }
    let cancelled = false;
    setLoadingHistory(true);
    getMessages(selectedId)
      .then((data) => {
        if (!cancelled) setMessages(data);
      })
      .catch((err) => {
        if (!cancelled) setError(err.message);
      })
      .finally(() => {
        if (!cancelled) setLoadingHistory(false);
      });
    return () => {
      cancelled = true;
    };
  }, [selectedId]);

  const handleSelect = useCallback((id) => {
    setError("");
    setSelectedId(id);
  }, []);

  const handleUpload = useCallback(async (file) => {
    setError("");
    setUploading(true);
    try {
      const doc = await uploadPdf(file);
      setDocuments((prev) => [doc, ...prev]);
      setSelectedId(doc.id);
    } catch (err) {
      setError(err.message);
    } finally {
      setUploading(false);
    }
  }, []);

  const handleSend = useCallback(
    async (question) => {
      if (selectedId === null || pendingDocId !== null) return;
      const docId = selectedId;
      setError("");

      // Show the user's message immediately
      setMessages((prev) => [
        ...prev,
        { id: `local-${Date.now()}`, role: "user", content: question },
      ]);
      setPendingDocId(docId);

      try {
        const data = await sendChat(docId, question);
        // Only append if the user is still looking at the same PDF
        if (selectedIdRef.current === docId) {
          setMessages((prev) => [
            ...prev,
            {
              id: `ai-${Date.now()}`,
              role: "assistant",
              content: data.answer,
              pages: data.pages,
            },
          ]);
        }
      } catch (err) {
        if (selectedIdRef.current === docId) {
          setMessages((prev) => [
            ...prev,
            {
              id: `err-${Date.now()}`,
              role: "assistant",
              content: err.message,
              isError: true,
            },
          ]);
        }
      } finally {
        setPendingDocId(null);
      }
    },
    [selectedId, pendingDocId],
  );

  return (
    <div className="flex h-full bg-slate-100 text-slate-800">
      <Sidebar
        documents={documents}
        selectedId={selectedId}
        loading={loadingDocs}
        uploading={uploading}
        onSelect={handleSelect}
        onUpload={handleUpload}
      />

      <main className="flex min-w-0 flex-1 flex-col">
        {error && (
          <div className="flex items-start justify-between gap-3 bg-red-50 px-4 py-2 text-sm text-red-700">
            <span>{error}</span>
            <button
              onClick={() => setError("")}
              className="font-medium hover:underline"
            >
              Dismiss
            </button>
          </div>
        )}

        <ChatWindow
          document={selectedDoc}
          messages={messages}
          loadingHistory={loadingHistory}
          isAnswering={isAnswering}
          onSend={handleSend}
        />
      </main>
    </div>
  );
}
