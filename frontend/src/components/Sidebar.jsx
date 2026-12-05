import UploadButton from "./UploadButton";

function formatDate(iso) {
  return new Date(iso).toLocaleDateString(undefined, {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
}

export default function Sidebar({
  documents,
  selectedId,
  loading,
  uploading,
  onSelect,
  onUpload,
}) {
  return (
    <aside className="flex w-72 shrink-0 flex-col border-r border-slate-200 bg-white">
      <div className="space-y-3 border-b border-slate-200 p-4">
        <h1 className="text-lg font-semibold text-slate-900">Chat with PDF</h1>
        <UploadButton uploading={uploading} onUpload={onUpload} />
      </div>

      <div className="flex-1 overflow-y-auto p-2">
        {loading && (
          <p className="p-3 text-sm text-slate-500">Loading documents...</p>
        )}

        {!loading && documents.length === 0 && (
          <p className="p-3 text-sm text-slate-500">
            No PDFs yet. Upload one to get started.
          </p>
        )}

        <ul className="space-y-1">
          {documents.map((doc) => {
            const active = doc.id === selectedId;
            return (
              <li key={doc.id}>
                <button
                  onClick={() => onSelect(doc.id)}
                  className={`w-full rounded-lg px-3 py-2.5 text-left transition ${
                    active
                      ? "bg-indigo-50 ring-1 ring-indigo-200"
                      : "hover:bg-slate-100"
                  }`}
                >
                  <p
                    className={`truncate text-sm font-medium ${
                      active ? "text-indigo-700" : "text-slate-800"
                    }`}
                    title={doc.title}
                  >
                    {doc.title}
                  </p>
                  <p className="mt-0.5 text-xs text-slate-500">
                    {formatDate(doc.uploaded_at)}
                    {doc.page_count > 0 && ` · ${doc.page_count} pages`}
                  </p>
                </button>
              </li>
            );
          })}
        </ul>
      </div>
    </aside>
  );
}
