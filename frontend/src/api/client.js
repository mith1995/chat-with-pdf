const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000/api";

// DRF returns errors in a few shapes: {error}, {detail} or {field: ["msg"]}.
function extractError(data) {
  if (!data) return null;
  if (typeof data.error === "string") return data.error;
  if (typeof data.detail === "string") return data.detail;
  const first = Object.values(data)[0];
  if (Array.isArray(first)) return first[0];
  if (typeof first === "string") return first;
  return null;
}

async function request(path, options = {}) {
  let res;
  try {
    res = await fetch(`${API_URL}${path}`, options);
  } catch {
    throw new Error("Cannot reach the server. Is the backend running?");
  }

  let data = null;
  try {
    data = await res.json();
  } catch {
    // response had no JSON body
  }

  if (!res.ok) {
    throw new Error(extractError(data) || `Request failed (${res.status})`);
  }
  return data;
}

export const getDocuments = () => request("/documents/");

export const getMessages = (documentId) =>
  request(`/documents/${documentId}/messages/`);

export const uploadPdf = (file) => {
  const formData = new FormData();
  formData.append("file", file);
  return request("/upload/", { method: "POST", body: formData });
};

export const sendChat = (documentId, question) =>
  request("/chat/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ document_id: documentId, question }),
  });
