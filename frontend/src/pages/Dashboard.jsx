import {
  Upload,
  Video,
  FileText,
  Database,
  MessageSquare,
  BookOpen,
  RefreshCw,
  Trash2,
} from "lucide-react";

import { useEffect, useRef, useState } from "react";

function Dashboard() {
  // ==================================================
  // UPLOAD
  // ==================================================

  const fileInputRef = useRef(null);

  const [uploading, setUploading] = useState(false);

  const [youtubeProcessing, setYoutubeProcessing] = useState(false);

  const [youtubeUrl, setYoutubeUrl] = useState("");

  const [uploadMessage, setUploadMessage] = useState("");

  const [deleting, setDeleting] = useState(false);

  // ==================================================
  // DASHBOARD DATA
  // ==================================================

  const [stats, setStats] = useState({
    total_videos: 0,
    processed_videos: 0,
    knowledge_chunks: 0,
  });

  const [videos, setVideos] = useState([]);

  const [loadingData, setLoadingData] = useState(true);

  const [refreshing, setRefreshing] = useState(false);

  // ==================================================
  // LOAD DATA
  // ==================================================

  const loadDashboardData = async (showLoader = false) => {
    if (showLoader) {
      setRefreshing(true);
    }

    try {
      const [statsResponse, videosResponse] = await Promise.all([
        fetch("http://127.0.0.1:8000/api/videos/stats"),

        fetch("http://127.0.0.1:8000/api/videos"),
      ]);

      if (!statsResponse.ok || !videosResponse.ok) {
        throw new Error("Failed to load dashboard data");
      }

      const statsData = await statsResponse.json();

      const videosData = await videosResponse.json();

      setStats({
        total_videos: statsData.total_videos ?? 0,

        processed_videos: statsData.processed_videos ?? 0,

        knowledge_chunks: statsData.knowledge_chunks ?? 0,
      });

      setVideos(Array.isArray(videosData.videos) ? videosData.videos : []);
    } catch (error) {
      console.error("Dashboard error:", error);
    } finally {
      setLoadingData(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    loadDashboardData();
  }, []);

  // ==================================================
  // PROCESSING POLLING
  // ==================================================

  useEffect(() => {
    const processing = uploading || youtubeProcessing;

    if (!processing) {
      return;
    }

    const intervalId = setInterval(async () => {
      try {
        const response = await fetch("http://127.0.0.1:8000/api/videos/status");

        if (!response.ok) {
          return;
        }

        const data = await response.json();

        await loadDashboardData();

        if (data.status === "completed") {
          setUploading(false);

          setYoutubeProcessing(false);

          setUploadMessage(`✓ ${data.message}`);
        }

        if (data.status === "error") {
          setUploading(false);

          setYoutubeProcessing(false);

          setUploadMessage(`Processing failed: ${data.message}`);
        }
      } catch (error) {
        console.error("Status error:", error);
      }
    }, 3000);

    return () => {
      clearInterval(intervalId);
    };
  }, [uploading, youtubeProcessing]);

  // ==================================================
  // FILE PICKER
  // ==================================================

  const openFilePicker = () => {
    if (uploading || youtubeProcessing) {
      return;
    }

    fileInputRef.current?.click();
  };

  // ==================================================
  // LOCAL UPLOAD
  // ==================================================

  const handleVideoUpload = async (event) => {
    const file = event.target.files?.[0];

    if (!file) {
      return;
    }

    if (!file.type.startsWith("video/")) {
      setUploadMessage("Please select a valid video file.");

      event.target.value = "";

      return;
    }

    const formData = new FormData();

    formData.append("file", file);

    setUploading(true);

    setUploadMessage(`Uploading ${file.name}...`);

    try {
      const response = await fetch("http://127.0.0.1:8000/api/videos/upload", {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Video upload failed.");
      }

      setUploadMessage(`✓ ${data.filename} uploaded. Processing started.`);

      await loadDashboardData();
    } catch (error) {
      console.error("Upload error:", error);

      setUploadMessage(error.message || "Could not upload video.");

      setUploading(false);
    } finally {
      event.target.value = "";
    }
  };

  // ==================================================
  // YOUTUBE
  // ==================================================

  const handleYouTubeSubmit = async () => {
    const url = youtubeUrl.trim();

    if (!url) {
      setUploadMessage("Please paste a YouTube URL.");

      return;
    }

    setYoutubeProcessing(true);

    setUploadMessage("Starting YouTube processing...");

    try {
      const response = await fetch("http://127.0.0.1:8000/api/videos/youtube", {
        method: "POST",

        headers: {
          "Content-Type": "application/json",
        },

        body: JSON.stringify({
          url,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "YouTube processing failed.");
      }

      setUploadMessage("✓ YouTube video accepted. Processing started.");

      setYoutubeUrl("");
    } catch (error) {
      console.error("YouTube error:", error);

      setYoutubeProcessing(false);

      setUploadMessage(error.message || "Could not process YouTube video.");
    }
  };

  // ==================================================
  // DELETE VIDEO
  // ==================================================

  const deleteVideo = async (video) => {
    const confirmed = window.confirm(
      `Delete "${video.title}"?\n\n` +
        `This will permanently remove the ` +
        `lecture, transcript, audio and ` +
        `AI knowledge.`,
    );

    if (!confirmed) {
      return;
    }

    setDeleting(true);

    try {
      const lectureId = video.filename.replace(/\.[^/.]+$/, "");

      const response = await fetch(
        `http://127.0.0.1:8000/api/videos/${encodeURIComponent(lectureId)}`,
        {
          method: "DELETE",
        },
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not delete lecture.");
      }

      setUploadMessage(`✓ ${video.title} deleted successfully.`);

      await loadDashboardData();
    } catch (error) {
      console.error("Delete error:", error);

      setUploadMessage(error.message || "Could not delete lecture.");
    } finally {
      setDeleting(false);
    }
  };

  // ==================================================
  // REFRESH
  // ==================================================

  const refreshDashboard = async () => {
    await loadDashboardData(true);
  };

  // ==================================================
  // RENDER
  // ==================================================

  return (
    <>
      {/* HEADER */}

      <header className="header">
        <div>
          <h1>Dashboard</h1>

          <p>Manage your course content and AI assistant.</p>
        </div>

        <input
          ref={fileInputRef}
          type="file"
          accept="video/*"
          style={{
            display: "none",
          }}
          onChange={handleVideoUpload}
        />

        <div
          style={{
            display: "flex",
            gap: "10px",
            alignItems: "center",
          }}
        >
          <button
            type="button"
            onClick={refreshDashboard}
            disabled={refreshing || uploading || youtubeProcessing}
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
              color: "#6b7280",
            }}
            title="Refresh"
          >
            <RefreshCw size={17} />
          </button>

          <button
            className="upload-button"
            type="button"
            onClick={openFilePicker}
            disabled={uploading || youtubeProcessing}
          >
            <Upload size={18} />

            {uploading ? "Uploading..." : "Upload Videos"}
          </button>
        </div>
      </header>

      {/* YOUTUBE */}

      <div
        className="panel"
        style={{
          marginBottom: "20px",
        }}
      >
        <div
          style={{
            marginBottom: "12px",
          }}
        >
          <h2
            style={{
              margin: 0,
              fontSize: "15px",
            }}
          >
            Add YouTube Lecture
          </h2>

          <p
            style={{
              margin: "4px 0 0",
              fontSize: "11px",
              color: "#858b99",
            }}
          >
            Paste a YouTube video link to add it to your knowledge base.
          </p>
        </div>

        <div
          style={{
            display: "flex",
            gap: "10px",
          }}
        >
          <input
            type="url"
            value={youtubeUrl}
            onChange={(event) => setYoutubeUrl(event.target.value)}
            placeholder={"https://www.youtube.com/watch?v=..."}
            disabled={youtubeProcessing || uploading}
            style={{
              flex: 1,
              padding: "11px 13px",
              border: "1px solid #dfe2ea",
              borderRadius: "9px",
              outline: "none",
              fontSize: "12px",
            }}
          />

          <button
            type="button"
            onClick={handleYouTubeSubmit}
            disabled={youtubeProcessing || uploading || !youtubeUrl.trim()}
            style={{
              border: "none",
              borderRadius: "9px",
              padding: "0 18px",
              background:
                youtubeProcessing || uploading || !youtubeUrl.trim()
                  ? "#d7d9e2"
                  : "#6366f1",
              color: "#ffffff",
              fontWeight: 600,
              fontSize: "12px",
              cursor:
                youtubeProcessing || uploading || !youtubeUrl.trim()
                  ? "not-allowed"
                  : "pointer",
            }}
          >
            {youtubeProcessing ? "Processing..." : "Add Lecture"}
          </button>
        </div>
      </div>

      {/* STATUS */}

      {uploadMessage && (
        <div
          style={{
            marginBottom: "20px",
            padding: "10px 14px",
            borderRadius: "8px",
            background: "#f5f3ff",
            color: "#5b50c9",
            border: "1px solid #e4e1ff",
            fontSize: "13px",
          }}
        >
          {uploadMessage}
        </div>
      )}

      {/* STATS */}

      <section className="stats">
        <div className="stat-card">
          <div className="stat-icon blue">
            <Video size={22} />
          </div>

          <div>
            <p>Total Videos</p>

            <h2>{loadingData ? "..." : stats.total_videos}</h2>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon green">
            <FileText size={22} />
          </div>

          <div>
            <p>Processed Videos</p>

            <h2>{loadingData ? "..." : stats.processed_videos}</h2>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon purple">
            <Database size={22} />
          </div>

          <div>
            <p>Knowledge Chunks</p>

            <h2>{loadingData ? "..." : stats.knowledge_chunks}</h2>
          </div>
        </div>
      </section>

      {/* CONTENT */}

      <section className="content-grid">
        {/* RECENT */}

        <div className="panel">
          <div className="panel-header">
            <div>
              <h2>Recent Videos</h2>

              <p>Your latest course material</p>
            </div>

            <button
              className="view-button"
              type="button"
              onClick={refreshDashboard}
            >
              Refresh
            </button>
          </div>

          <div className="video-list">
            {loadingData ? (
              <div
                style={{
                  padding: "30px",
                  textAlign: "center",
                  color: "#9ca3af",
                }}
              >
                Loading...
              </div>
            ) : videos.length === 0 ? (
              <div
                style={{
                  padding: "30px",
                  textAlign: "center",
                  color: "#9ca3af",
                }}
              >
                No videos yet.
              </div>
            ) : (
              videos.slice(0, 5).map((video) => (
                <div
                  className="video-row"
                  key={`${video.source}-${video.filename}`}
                >
                  <div className="video-info">
                    <div className="video-icon">
                      <Video size={20} />
                    </div>

                    <div>
                      <strong>{video.title}</strong>

                      <span>
                        {video.chunks > 0
                          ? `${video.chunks} knowledge chunks`
                          : "Processing..."}
                      </span>
                    </div>
                  </div>

                  <div
                    style={{
                      display: "flex",
                      alignItems: "center",
                      gap: "9px",
                    }}
                  >
                    <span
                      className={`status ${
                        video.status === "Ready" ? "ready" : "processing"
                      }`}
                    >
                      {video.status}
                    </span>

                    <button
                      type="button"
                      disabled={deleting}
                      onClick={() => deleteVideo(video)}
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
                      title="Delete lecture"
                    >
                      <Trash2 size={15} />
                    </button>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        {/* QUICK ACTIONS */}

        <div className="panel">
          <div className="panel-header">
            <div>
              <h2>Quick Actions</h2>

              <p>Get started quickly</p>
            </div>
          </div>

          <div className="quick-actions">
            <button
              className="action-card"
              type="button"
              onClick={openFilePicker}
            >
              <div className="action-icon blue">
                <Upload size={20} />
              </div>

              <div>
                <strong>Upload Videos</strong>

                <span>Add new course material</span>
              </div>
            </button>

            <button
              className="action-card"
              type="button"
              onClick={() => {
                window.location.href = "/chat";
              }}
            >
              <div className="action-icon purple">
                <MessageSquare size={20} />
              </div>

              <div>
                <strong>Ask AI</strong>

                <span>Ask about your lectures</span>
              </div>
            </button>

            <button
              className="action-card"
              type="button"
              onClick={() => {
                window.location.href = "/knowledge-base";
              }}
            >
              <div className="action-icon green">
                <BookOpen size={20} />
              </div>

              <div>
                <strong>Knowledge Base</strong>

                <span>Manage course content</span>
              </div>
            </button>
          </div>
        </div>
      </section>

      <style>{`

        button:hover {
          transition: all 0.2s ease;
        }

      `}</style>
    </>
  );
}

export default Dashboard;
