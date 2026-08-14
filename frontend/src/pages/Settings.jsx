import {
  Server,
  Cpu,
  Brain,
  Database,
  Mic2,
  RefreshCw,
  CheckCircle2,
  XCircle,
} from "lucide-react";

import { useEffect, useState } from "react";

function Settings() {
  const [settings, setSettings] = useState(null);

  const [loading, setLoading] = useState(true);

  const [refreshing, setRefreshing] = useState(false);

  // ==================================================
  // LOAD SETTINGS
  // ==================================================

  const loadSettings = async (showLoader = false) => {
    if (showLoader) {
      setRefreshing(true);
    }

    try {
      const response = await fetch("http://127.0.0.1:8000/api/settings");

      if (!response.ok) {
        throw new Error("Failed to load settings");
      }

      const data = await response.json();

      setSettings(data);
    } catch (error) {
      console.error("Settings error:", error);

      setSettings(null);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  // ==================================================
  // INITIAL LOAD
  // ==================================================

  useEffect(() => {
    loadSettings();
  }, []);

  // ==================================================
  // STATUS UI
  // ==================================================

  const StatusBadge = ({ status }) => {
    const online = String(status).toLowerCase() === "online";

    return (
      <span
        style={{
          display: "inline-flex",
          alignItems: "center",
          gap: "5px",
          padding: "5px 9px",
          borderRadius: "7px",
          background: online ? "#ecfdf5" : "#fef2f2",
          color: online ? "#059669" : "#dc2626",
          fontSize: "10px",
          fontWeight: 700,
        }}
      >
        {online ? <CheckCircle2 size={12} /> : <XCircle size={12} />}

        {status}
      </span>
    );
  };

  // ==================================================
  // LOADING
  // ==================================================

  if (loading) {
    return (
      <div>
        <header className="header">
          <div>
            <h1>Settings</h1>

            <p>System configuration and status.</p>
          </div>
        </header>

        <div
          className="panel"
          style={{
            padding: "50px",
            textAlign: "center",
            color: "#9ca3af",
          }}
        >
          Loading settings...
        </div>
      </div>
    );
  }

  // ==================================================
  // ERROR
  // ==================================================

  if (!settings) {
    return (
      <div>
        <header className="header">
          <div>
            <h1>Settings</h1>

            <p>System configuration and status.</p>
          </div>

          <button
            type="button"
            onClick={() => loadSettings(true)}
            style={{
              width: "38px",
              height: "38px",
              borderRadius: "9px",
              border: "1px solid #e5e7eb",
              background: "#ffffff",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              cursor: "pointer",
            }}
          >
            <RefreshCw size={17} />
          </button>
        </header>

        <div
          className="panel"
          style={{
            padding: "50px",
            textAlign: "center",
          }}
        >
          <XCircle size={35} color="#dc2626" />

          <h3
            style={{
              marginTop: "12px",
              color: "#374151",
            }}
          >
            Could not load settings
          </h3>

          <p
            style={{
              color: "#9ca3af",
              fontSize: "13px",
            }}
          >
            Make sure the backend is running.
          </p>
        </div>
      </div>
    );
  }

  // ==================================================
  // MAIN UI
  // ==================================================

  return (
    <div>
      {/* ============================================
          HEADER
      ============================================ */}

      <header className="header">
        <div>
          <h1>Settings</h1>

          <p>System configuration and status.</p>
        </div>

        <button
          type="button"
          onClick={() => loadSettings(true)}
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
          title="Refresh"
        >
          <RefreshCw
            size={17}
            style={{
              animation: refreshing ? "spin 1s linear infinite" : "none",
            }}
          />
        </button>
      </header>

      {/* ============================================
          SYSTEM STATUS
      ============================================ */}

      <section
        className="stats"
        style={{
          marginBottom: "20px",
        }}
      >
        {/* Backend */}

        <div className="stat-card">
          <div className="stat-icon blue">
            <Server size={22} />
          </div>

          <div>
            <p>Backend</p>

            <StatusBadge status={settings.backend?.status || "Offline"} />
          </div>
        </div>

        {/* Ollama */}

        <div className="stat-card">
          <div className="stat-icon purple">
            <Cpu size={22} />
          </div>

          <div>
            <p>Ollama</p>

            <StatusBadge status={settings.ollama?.status || "Offline"} />
          </div>
        </div>

        {/* Embedding */}

        <div className="stat-card">
          <div className="stat-icon green">
            <Brain size={22} />
          </div>

          <div>
            <p>Embedding Model</p>

            <strong
              style={{
                fontSize: "13px",
                color: "#374151",
              }}
            >
              {settings.embedding_model}
            </strong>
          </div>
        </div>
      </section>

      {/* ============================================
          CONFIGURATION
      ============================================ */}

      <section
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(2, minmax(0, 1fr))",
          gap: "18px",
        }}
      >
        {/* LLM */}

        <div className="panel">
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: "12px",
            }}
          >
            <div className="action-icon purple">
              <Cpu size={20} />
            </div>

            <div>
              <h2>Language Model</h2>

              <p
                style={{
                  marginTop: "4px",
                  color: "#8a90a0",
                  fontSize: "12px",
                }}
              >
                Used for answer generation
              </p>
            </div>
          </div>

          <div
            style={{
              marginTop: "22px",
              padding: "14px",
              borderRadius: "10px",
              background: "#f8f8fc",
              border: "1px solid #ececf3",
            }}
          >
            <span
              style={{
                fontSize: "11px",
                color: "#8a90a0",
              }}
            >
              Current model
            </span>

            <div
              style={{
                marginTop: "4px",
                fontSize: "15px",
                fontWeight: 700,
                color: "#333846",
              }}
            >
              {settings.llm_model}
            </div>
          </div>
        </div>

        {/* Embeddings */}

        <div className="panel">
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: "12px",
            }}
          >
            <div className="action-icon green">
              <Brain size={20} />
            </div>

            <div>
              <h2>Embeddings</h2>

              <p
                style={{
                  marginTop: "4px",
                  color: "#8a90a0",
                  fontSize: "12px",
                }}
              >
                Semantic search model
              </p>
            </div>
          </div>

          <div
            style={{
              marginTop: "22px",
              padding: "14px",
              borderRadius: "10px",
              background: "#f8f8fc",
              border: "1px solid #ececf3",
            }}
          >
            <span
              style={{
                fontSize: "11px",
                color: "#8a90a0",
              }}
            >
              Current model
            </span>

            <div
              style={{
                marginTop: "4px",
                fontSize: "15px",
                fontWeight: 700,
                color: "#333846",
              }}
            >
              {settings.embedding_model}
            </div>
          </div>
        </div>

        {/* Transcription */}

        <div className="panel">
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: "12px",
            }}
          >
            <div className="action-icon blue">
              <MicIcon />
            </div>

            <div>
              <h2>Transcription</h2>

              <p
                style={{
                  marginTop: "4px",
                  color: "#8a90a0",
                  fontSize: "12px",
                }}
              >
                Video-to-text processing
              </p>
            </div>
          </div>

          <div
            style={{
              marginTop: "22px",
              padding: "14px",
              borderRadius: "10px",
              background: "#f8f8fc",
              border: "1px solid #ececf3",
            }}
          >
            <span
              style={{
                fontSize: "11px",
                color: "#8a90a0",
              }}
            >
              Current model
            </span>

            <div
              style={{
                marginTop: "4px",
                fontSize: "15px",
                fontWeight: 700,
                color: "#333846",
              }}
            >
              {settings.transcription_model}
            </div>
          </div>
        </div>

        {/* Vector storage */}

        <div className="panel">
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: "12px",
            }}
          >
            <div className="action-icon blue">
              <Database size={20} />
            </div>

            <div>
              <h2>Vector Storage</h2>

              <p
                style={{
                  marginTop: "4px",
                  color: "#8a90a0",
                  fontSize: "12px",
                }}
              >
                Knowledge retrieval storage
              </p>
            </div>
          </div>

          <div
            style={{
              marginTop: "22px",
              padding: "14px",
              borderRadius: "10px",
              background: "#f8f8fc",
              border: "1px solid #ececf3",
            }}
          >
            <span
              style={{
                fontSize: "11px",
                color: "#8a90a0",
              }}
            >
              Storage
            </span>

            <div
              style={{
                marginTop: "4px",
                fontSize: "15px",
                fontWeight: 700,
                color: "#333846",
              }}
            >
              {settings.vector_store}
            </div>
          </div>
        </div>
      </section>

      {/* ============================================
          INFORMATION
      ============================================ */}

      <div
        className="panel"
        style={{
          marginTop: "18px",
        }}
      >
        <h2>System Information</h2>

        <div
          style={{
            marginTop: "18px",
            display: "grid",
            gridTemplateColumns: "repeat(2, minmax(0, 1fr))",
            gap: "12px",
          }}
        >
          <InfoRow label="Backend API" value="http://127.0.0.1:8000" />

          <InfoRow label="Embedding API" value="Ollama / bge-m3" />

          <InfoRow label="LLM API" value="Ollama / llama3.2" />

          <InfoRow label="Vector Store" value={settings.vector_store} />
        </div>
      </div>

      <style>{`

        @keyframes spin {

          from {
            transform: rotate(0deg);
          }

          to {
            transform: rotate(360deg);
          }

        }

      `}</style>
    </div>
  );
}

/* ==================================================
   SMALL COMPONENTS
================================================== */

function InfoRow({ label, value }) {
  return (
    <div
      style={{
        padding: "12px 14px",
        borderRadius: "9px",
        background: "#fafafa",
        border: "1px solid #ececf3",
      }}
    >
      <div
        style={{
          fontSize: "10px",
          color: "#9ca1ae",
          marginBottom: "4px",
        }}
      >
        {label}
      </div>

      <div
        style={{
          fontSize: "12px",
          fontWeight: 600,
          color: "#424754",
          wordBreak: "break-word",
        }}
      >
        {value}
      </div>
    </div>
  );
}

/* Small microphone icon without adding another
   package/component dependency */

function MicIcon() {
  return (
    <svg
      width="20"
      height="20"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <rect x="9" y="2" width="6" height="12" rx="3" />

      <path d="M5 10a7 7 0 0 0 14 0" />

      <line x1="12" y1="19" x2="12" y2="22" />

      <line x1="8" y1="22" x2="16" y2="22" />
    </svg>
  );
}

export default Settings;
