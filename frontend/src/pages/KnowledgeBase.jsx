import {
  BookOpen,
  Search,
  Clock,
  FileText,
  Video,
  RefreshCw,
  Trash2,
  Sparkles,
} from "lucide-react";

import { useEffect, useState } from "react";

function KnowledgeBase() {
  const [documents, setDocuments] = useState([]);

  const [search, setSearch] = useState("");

  const [loading, setLoading] = useState(true);

  const [refreshing, setRefreshing] = useState(false);

  const [selectedDocument, setSelectedDocument] = useState(null);

  const [deleting, setDeleting] = useState(false);

  const [activeTab, setActiveTab] = useState("summary");

  // ==================================================
  // LOAD
  // ==================================================

  const loadKnowledgeBase = async (showLoader = false) => {
    if (showLoader) {
      setRefreshing(true);
    }

    try {
      const response = await fetch("http://127.0.0.1:8000/api/knowledge");

      if (!response.ok) {
        throw new Error("Failed to load knowledge base");
      }

      const data = await response.json();

      setDocuments(Array.isArray(data.documents) ? data.documents : []);
    } catch (error) {
      console.error("Knowledge base error:", error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    loadKnowledgeBase();
  }, []);

  // ==================================================
  // SEARCH
  // ==================================================

  const filteredDocuments = documents.filter((document) => {
    const query = search.toLowerCase().trim();

    if (!query) {
      return true;
    }

    return (
      document.title?.toLowerCase().includes(query) ||
      document.filename?.toLowerCase().includes(query)
    );
  });

  // ==================================================
  // DURATION
  // ==================================================

  const formatDuration = (seconds) => {
    const totalSeconds = Math.floor(Number(seconds) || 0);

    const hours = Math.floor(totalSeconds / 3600);

    const minutes = Math.floor((totalSeconds % 3600) / 60);

    const remainingSeconds = totalSeconds % 60;

    if (hours > 0) {
      return (
        `${hours}:${String(minutes).padStart(2, "0")}:` +
        `${String(remainingSeconds).padStart(2, "0")}`
      );
    }

    return `${minutes}:` + `${String(remainingSeconds).padStart(2, "0")}`;
  };

  // ==================================================
  // OPEN LECTURE
  // ==================================================

  const openDocument = async (document) => {
    try {
      const response = await fetch(
        `http://127.0.0.1:8000/api/knowledge/${encodeURIComponent(
          document.id,
        )}`,
      );

      if (!response.ok) {
        throw new Error("Could not load lecture details");
      }

      const data = await response.json();

      setSelectedDocument({
        ...document,

        fullData: data,
      });

      setActiveTab(data.has_summary ? "summary" : "transcript");
    } catch (error) {
      console.error("Document error:", error);
    }
  };

  // ==================================================
  // DELETE
  // ==================================================

  const deleteDocument = async (document) => {
    const confirmed = window.confirm(
      `Delete "${document.title}"?\n\n` +
        `This will permanently remove the ` +
        `lecture, transcript, audio, summary ` +
        `and AI knowledge.`,
    );

    if (!confirmed) {
      return;
    }

    setDeleting(true);

    try {
      const response = await fetch(
        `http://127.0.0.1:8000/api/videos/${encodeURIComponent(document.id)}`,
        {
          method: "DELETE",
        },
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not delete lecture.");
      }

      setSelectedDocument(null);

      setDocuments((previous) =>
        previous.filter((item) => item.id !== document.id),
      );
    } catch (error) {
      console.error("Delete error:", error);

      alert(error.message || "Could not delete lecture.");
    } finally {
      setDeleting(false);
    }
  };

  // ==================================================
  // RENDER
  // ==================================================

  return (
    <div>
      {/* ============================================
          HEADER
      ============================================ */}

      <header className="header">
        <div>
          <h1>Knowledge Base</h1>

          <p>Your processed course material.</p>
        </div>

        <button
          type="button"
          onClick={() => loadKnowledgeBase(true)}
          disabled={refreshing}
          style={{
            width: "38px",
            height: "38px",
            borderRadius: "9px",
            border: "1px solid #e5e7eb",
            background: "#ffffff",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            cursor: refreshing ? "not-allowed" : "pointer",
            color: "#6b7280",
          }}
        >
          <RefreshCw size={17} />
        </button>
      </header>

      {/* ============================================
          CONTENT
      ============================================ */}

      <div className="panel">
        <div className="panel-header">
          <div>
            <h2>Course Content</h2>

            <p>
              {documents.length} lecture
              {documents.length === 1 ? "" : "s"} available
            </p>
          </div>

          <div
            style={{
              position: "relative",
            }}
          >
            <Search
              size={16}
              style={{
                position: "absolute",
                left: "10px",
                top: "10px",
                color: "#9ca3af",
              }}
            />

            <input
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder={"Search lectures..."}
              style={{
                width: "220px",
                padding: "9px 12px 9px 34px",
                border: "1px solid #e5e7eb",
                borderRadius: "8px",
                outline: "none",
                fontSize: "12px",
              }}
            />
          </div>
        </div>

        {loading ? (
          <div
            style={{
              padding: "50px 20px",
              textAlign: "center",
              color: "#9ca3af",
            }}
          >
            Loading knowledge base...
          </div>
        ) : filteredDocuments.length === 0 ? (
          <div
            style={{
              padding: "60px 20px",
              textAlign: "center",
              color: "#9ca3af",
            }}
          >
            <BookOpen size={36} />

            <p>
              {search
                ? "No lectures match your search."
                : "No processed lectures yet."}
            </p>
          </div>
        ) : (
          <div className="video-list">
            {filteredDocuments.map((document) => (
              <div className="video-row" key={document.id}>
                <button
                  type="button"
                  onClick={() => openDocument(document)}
                  style={{
                    flex: 1,
                    display: "flex",
                    alignItems: "center",
                    border: "none",
                    background: "transparent",
                    cursor: "pointer",
                    fontFamily: "inherit",
                    textAlign: "left",
                    padding: 0,
                  }}
                >
                  <div className="video-info">
                    <div className="video-icon">
                      <Video size={20} />
                    </div>

                    <div>
                      <strong>{document.title}</strong>

                      <span>
                        {document.has_summary
                          ? "AI summary available"
                          : "Summary pending"}
                      </span>
                    </div>
                  </div>
                </button>

                <div
                  style={{
                    display: "flex",
                    alignItems: "center",
                    gap: "14px",
                  }}
                >
                  <span
                    style={{
                      display: "flex",
                      alignItems: "center",
                      gap: "5px",
                      color: "#7b8191",
                      fontSize: "11px",
                    }}
                  >
                    <FileText size={14} />

                    {document.total_chunks}
                  </span>

                  <span
                    style={{
                      display: "flex",
                      alignItems: "center",
                      gap: "5px",
                      color: "#7b8191",
                      fontSize: "11px",
                    }}
                  >
                    <Clock size={14} />

                    {formatDuration(document.duration)}
                  </span>

                  <span className="status ready">Ready</span>

                  <button
                    type="button"
                    disabled={deleting}
                    onClick={(event) => {
                      event.stopPropagation();

                      deleteDocument(document);
                    }}
                    style={{
                      width: "32px",
                      height: "32px",
                      border: "none",
                      borderRadius: "8px",
                      background: "#fff1f2",
                      color: "#dc2626",
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "center",
                      cursor: deleting ? "not-allowed" : "pointer",
                    }}
                  >
                    <Trash2 size={15} />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* ============================================
          LECTURE MODAL
      ============================================ */}

      {selectedDocument && (
        <div
          onClick={() => setSelectedDocument(null)}
          style={{
            position: "fixed",
            inset: 0,
            background: "rgba(15,18,30,0.55)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            padding: "24px",
            zIndex: 9999,
          }}
        >
          <div
            onClick={(event) => event.stopPropagation()}
            style={{
              width: "min(950px, 95vw)",
              maxHeight: "88vh",
              overflowY: "auto",
              background: "#ffffff",
              borderRadius: "16px",
              padding: "24px",
              boxShadow: "0 30px 80px rgba(0,0,0,0.25)",
            }}
          >
            {/* HEADER */}

            <div
              style={{
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                marginBottom: "20px",
              }}
            >
              <div>
                <h2
                  style={{
                    margin: 0,
                    fontSize: "20px",
                    color: "#171a24",
                  }}
                >
                  {selectedDocument.title}
                </h2>

                <p
                  style={{
                    margin: "6px 0 0",
                    color: "#8a90a0",
                    fontSize: "12px",
                  }}
                >
                  {selectedDocument.total_chunks} chunks ·{" "}
                  {formatDuration(selectedDocument.duration)}
                </p>
              </div>

              <button
                type="button"
                onClick={() => setSelectedDocument(null)}
                style={{
                  border: "none",
                  background: "#f4f5f8",
                  borderRadius: "8px",
                  width: "34px",
                  height: "34px",
                  cursor: "pointer",
                  fontSize: "18px",
                }}
              >
                ×
              </button>
            </div>

            {/* TABS */}

            <div
              style={{
                display: "flex",
                gap: "8px",
                marginBottom: "20px",
                borderBottom: "1px solid #eceef3",
                paddingBottom: "10px",
              }}
            >
              <button
                type="button"
                onClick={() => setActiveTab("summary")}
                disabled={!selectedDocument.fullData?.has_summary}
                style={{
                  border: "none",
                  borderRadius: "8px",
                  padding: "9px 14px",
                  background:
                    activeTab === "summary" ? "#eef2ff" : "transparent",
                  color: activeTab === "summary" ? "#4f46e5" : "#777d8b",
                  fontWeight: 600,
                  fontSize: "12px",
                  cursor: selectedDocument.fullData?.has_summary
                    ? "pointer"
                    : "not-allowed",
                }}
              >
                <Sparkles
                  size={14}
                  style={{
                    marginRight: "6px",
                    verticalAlign: "middle",
                  }}
                />
                AI Summary
              </button>

              <button
                type="button"
                onClick={() => setActiveTab("transcript")}
                style={{
                  border: "none",
                  borderRadius: "8px",
                  padding: "9px 14px",
                  background:
                    activeTab === "transcript" ? "#eef2ff" : "transparent",
                  color: activeTab === "transcript" ? "#4f46e5" : "#777d8b",
                  fontWeight: 600,
                  fontSize: "12px",
                  cursor: "pointer",
                }}
              >
                <FileText
                  size={14}
                  style={{
                    marginRight: "6px",
                    verticalAlign: "middle",
                  }}
                />
                Transcript
              </button>
            </div>

            {/* SUMMARY */}

            {activeTab === "summary" && (
              <div
                style={{
                  padding: "20px",
                  background: "#fafaff",
                  border: "1px solid #ececf3",
                  borderRadius: "12px",
                  color: "#3f4654",
                  fontSize: "14px",
                  lineHeight: "1.8",
                  whiteSpace: "pre-wrap",
                }}
              >
                {selectedDocument.fullData?.summary ||
                  "Summary is not available yet."}
              </div>
            )}

            {/* TRANSCRIPT */}

            {activeTab === "transcript" && (
              <div>
                {(selectedDocument.fullData?.chunks || []).map(
                  (chunk, index) => (
                    <div
                      key={index}
                      style={{
                        padding: "14px 0",
                        borderBottom: "1px solid #f0f1f5",
                      }}
                    >
                      <div
                        style={{
                          display: "flex",
                          alignItems: "center",
                          gap: "8px",
                          marginBottom: "6px",
                        }}
                      >
                        <span
                          style={{
                            fontSize: "10px",
                            fontWeight: 700,
                            color: "#6366f1",
                            background: "#eef2ff",
                            padding: "4px 7px",
                            borderRadius: "6px",
                          }}
                        >
                          {formatDuration(chunk.start)}
                        </span>

                        <span
                          style={{
                            color: "#9ca3af",
                          }}
                        >
                          →
                        </span>

                        <span
                          style={{
                            fontSize: "10px",
                            color: "#9ca3af",
                          }}
                        >
                          {formatDuration(chunk.end)}
                        </span>
                      </div>

                      <p
                        style={{
                          margin: 0,
                          color: "#444a58",
                          fontSize: "13px",
                          lineHeight: 1.7,
                        }}
                      >
                        {chunk.text}
                      </p>
                    </div>
                  ),
                )}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

export default KnowledgeBase;
