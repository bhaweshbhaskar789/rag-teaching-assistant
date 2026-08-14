import { useEffect, useRef, useState } from "react";

import { Send, User, Sparkles, Plus, BookOpen } from "lucide-react";

function Chat() {
  // ==================================================
  // STATE
  // ==================================================

  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  const messagesEndRef = useRef(null);
  const textareaRef = useRef(null);

  // ==================================================
  // AUTO SCROLL
  // ==================================================

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, loading]);

  // ==================================================
  // SEND MESSAGE
  // ==================================================

  const sendMessage = async () => {
    const trimmedQuestion = question.trim();

    if (!trimmedQuestion || loading) {
      return;
    }

    // ----------------------------------------------
    // USER MESSAGE
    // ----------------------------------------------

    const userMessage = {
      role: "user",
      content: trimmedQuestion,
    };

    setMessages((previous) => [...previous, userMessage]);

    setQuestion("");
    setLoading(true);

    try {
      // --------------------------------------------
      // API REQUEST
      // --------------------------------------------

      const response = await fetch("http://127.0.0.1:8000/api/chat", {
        method: "POST",

        headers: {
          "Content-Type": "application/json",
        },

        body: JSON.stringify({
          question: trimmedQuestion,
        }),
      });

      // --------------------------------------------
      // ERROR RESPONSE
      // --------------------------------------------

      if (!response.ok) {
        let errorMessage = "Backend request failed.";

        try {
          const errorData = await response.json();

          if (errorData?.detail) {
            errorMessage = errorData.detail;
          }
        } catch {
          // Response wasn't JSON
        }

        throw new Error(errorMessage);
      }

      // --------------------------------------------
      // SUCCESS RESPONSE
      // --------------------------------------------

      const data = await response.json();

      console.log("CHAT RESPONSE:", data);

      const answer = typeof data?.answer === "string" ? data.answer.trim() : "";

      const aiMessage = {
        role: "assistant",

        content:
          answer ||
          "I couldn't generate an answer from the available course material.",
      };

      setMessages((previous) => [...previous, aiMessage]);
    } catch (error) {
      console.error("Chat error:", error);

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",

          isError: true,

          content:
            error?.message || "Sorry, I couldn't connect to the backend.",
        },
      ]);
    } finally {
      setLoading(false);

      setTimeout(() => {
        textareaRef.current?.focus();
      }, 100);
    }
  };

  // ==================================================
  // KEYBOARD
  // ==================================================

  const handleKeyDown = (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();

      sendMessage();
    }
  };

  // ==================================================
  // NEW CHAT
  // ==================================================

  const startNewChat = () => {
    setMessages([]);
    setQuestion("");

    setTimeout(() => {
      textareaRef.current?.focus();
    }, 100);
  };

  // ==================================================
  // SUGGESTION
  // ==================================================

  const useSuggestion = (text) => {
    setQuestion(text);

    setTimeout(() => {
      textareaRef.current?.focus();
    }, 100);
  };

  // ==================================================
  // UI
  // ==================================================

  return (
    <>
      <style>{`

        /* =========================================
           CHAT PAGE
        ========================================= */

        .chat-page {
          height: calc(100vh - 72px);

          display: flex;
          flex-direction: column;

          background: #ffffff;

          border: 1px solid #e7e9f0;

          border-radius: 16px;

          overflow: hidden;
        }


        /* =========================================
           HEADER
        ========================================= */

        .chat-topbar {
          height: 72px;

          padding: 0 24px;

          border-bottom:
            1px solid #eceef3;

          display: flex;

          align-items: center;

          justify-content: space-between;

          flex-shrink: 0;

          background: #ffffff;
        }


        .chat-title {
          display: flex;

          align-items: center;

          gap: 12px;
        }


        .chat-ai-icon {
          width: 40px;
          height: 40px;

          border-radius: 12px;

          background:
            linear-gradient(
              135deg,
              #6366f1,
              #8b5cf6
            );

          color: white;

          display: flex;

          align-items: center;

          justify-content: center;

          box-shadow:
            0 5px 15px
            rgba(
              99,
              102,
              241,
              0.25
            );
        }


        .chat-title h1 {
          font-size: 16px;

          font-weight: 700;

          color: #171a24;

          margin: 0 0 3px 0;
        }


        .chat-status {
          display: flex;

          align-items: center;

          gap: 6px;

          font-size: 11px;

          color: #7b8191;
        }


        .chat-status-dot {
          width: 7px;
          height: 7px;

          border-radius: 50%;

          background: #22c55e;
        }


        /* =========================================
           NEW CHAT
        ========================================= */

        .new-chat {
          display: flex;

          align-items: center;

          gap: 7px;

          padding: 9px 13px;

          border:
            1px solid #e1e4eb;

          border-radius: 9px;

          background: #ffffff;

          color: #454b59;

          font-size: 12px;

          font-weight: 600;

          cursor: pointer;

          transition:
            all 0.2s ease;
        }


        .new-chat:hover {
          border-color: #c7c9ff;

          background: #f7f7ff;

          color: #4f46e5;
        }


        /* =========================================
           MESSAGE AREA
        ========================================= */

        .chat-messages {
          flex: 1;

          overflow-y: auto;

          background:
            radial-gradient(
              circle at 50% 0%,
              #fafaff 0%,
              #ffffff 45%
            );
        }


        .chat-messages::-webkit-scrollbar {
          width: 6px;
        }


        .chat-messages::-webkit-scrollbar-track {
          background: transparent;
        }


        .chat-messages::-webkit-scrollbar-thumb {
          background: #d9dce5;

          border-radius: 10px;
        }


        /* =========================================
           EMPTY STATE
        ========================================= */

        .chat-empty {
          min-height: 100%;

          display: flex;

          flex-direction: column;

          align-items: center;

          justify-content: center;

          padding: 40px 20px;

          text-align: center;
        }


        .chat-empty-icon {
          width: 68px;
          height: 68px;

          border-radius: 20px;

          background:
            linear-gradient(
              135deg,
              #eef2ff,
              #f5f3ff
            );

          color: #6366f1;

          display: flex;

          align-items: center;

          justify-content: center;

          margin-bottom: 20px;

          box-shadow:
            0 10px 30px
            rgba(
              99,
              102,
              241,
              0.1
            );
        }


        .chat-empty h2 {
          font-size: 23px;

          color: #171a24;

          margin: 0 0 8px 0;
        }


        .chat-empty-description {
          max-width: 470px;

          color: #858b99;

          font-size: 13px;

          line-height: 1.6;

          margin: 0 0 28px 0;
        }


        /* =========================================
           SUGGESTIONS
        ========================================= */

        .suggestions {
          display: grid;

          grid-template-columns:
            repeat(3, 1fr);

          gap: 10px;

          width:
            min(
              720px,
              100%
            );
        }


        .suggestion-card {
          display: flex;

          align-items: center;

          gap: 9px;

          padding: 12px 13px;

          border:
            1px solid #e7e9f0;

          border-radius: 11px;

          background: #ffffff;

          color: #555b68;

          font-size: 12px;

          text-align: left;

          cursor: pointer;

          transition:
            all 0.2s ease;
        }


        .suggestion-card svg {
          flex-shrink: 0;

          color: #6366f1;
        }


        .suggestion-card:hover {
          border-color: #c7c9ff;

          background: #fafaff;

          transform:
            translateY(-1px);

          box-shadow:
            0 5px 15px
            rgba(
              99,
              102,
              241,
              0.08
            );
        }


        /* =========================================
           MESSAGE LIST
        ========================================= */

        .message-list {
          width: 100%;

          max-width: 900px;

          margin: 0 auto;

          padding:
            30px
            28px
            20px;
        }


        .chat-message {
          width: 100%;

          display: flex;

          align-items: flex-start;

          gap: 12px;

          margin-bottom: 28px;
        }


        .chat-message-user {
          justify-content:
            flex-end;
        }


        .chat-message-ai {
          justify-content:
            flex-start;
        }


        /* =========================================
           AVATARS
        ========================================= */

        .message-avatar {
          width: 34px;
          height: 34px;

          flex-shrink: 0;

          border-radius: 10px;

          display: flex;

          align-items: center;

          justify-content: center;
        }


        .message-avatar-ai {
          background:
            linear-gradient(
              135deg,
              #eef2ff,
              #f5f3ff
            );

          color: #6366f1;
        }


        .message-avatar-user {
          background: #171a24;

          color: #ffffff;
        }


        /* =========================================
           MESSAGE BODY
        ========================================= */

        .message-body {
          display: block;

          width: auto;

          max-width: 700px;

          min-width: 0;
        }


        .message-name {
          display: block;

          font-size: 11px;

          font-weight: 600;

          color: #8a90a0;

          margin-bottom: 6px;
        }


        .message-text {
          display: block;

          width: fit-content;

          max-width: 100%;

          font-size: 14px;

          line-height: 1.7;

          white-space: pre-wrap;

          word-break: break-word;
        }


        /* =========================================
           USER MESSAGE
        ========================================= */

        .user-bubble {
          background:
            linear-gradient(
              135deg,
              #6366f1,
              #7357e8
            ) !important;

          color: #ffffff !important;

          padding:
            11px
            15px;

          border-radius:
            15px
            5px
            15px
            15px;

          box-shadow:
            0 5px 15px
            rgba(
              99,
              102,
              241,
              0.18
            );
        }


        /* =========================================
           AI MESSAGE
        ========================================= */

        .ai-response {
          background: #f7f7fb;

          color: #333846;

          padding:
            13px
            16px;

          border-radius:
            5px
            15px
            15px
            15px;

          border:
            1px solid #ececf3;

          min-width: 100px;

          line-height: 1.8;

          box-shadow:
            0 3px 10px
            rgba(
              25,
              30,
              50,
              0.03
            );
        }


        /* =========================================
           ERROR MESSAGE
        ========================================= */

        .ai-error {
          background: #fef2f2;

          color: #b91c1c;

          padding:
            13px
            16px;

          border-radius:
            5px
            15px
            15px
            15px;

          border:
            1px solid #fecaca;

          line-height: 1.7;
        }


        /* =========================================
           TYPING INDICATOR
        ========================================= */

        .typing {
          display: flex;

          align-items: center;

          gap: 4px;

          min-height: 25px;

          padding-top: 7px;
        }


        .typing span {
          width: 6px;
          height: 6px;

          border-radius: 50%;

          background: #9da1ae;

          animation:
            typingAnimation
            1.2s infinite;
        }


        .typing span:nth-child(2) {
          animation-delay:
            0.15s;
        }


        .typing span:nth-child(3) {
          animation-delay:
            0.3s;
        }


        @keyframes typingAnimation {

          0%,
          60%,
          100% {
            opacity: 0.3;

            transform:
              translateY(0);
          }

          30% {
            opacity: 1;

            transform:
              translateY(-3px);
          }
        }


        /* =========================================
           COMPOSER
        ========================================= */

        .chat-composer-area {
          flex-shrink: 0;

          padding:
            10px
            24px
            16px;

          background: #ffffff;

          border-top:
            1px solid #f0f1f5;
        }


        .chat-composer {
          max-width: 900px;

          margin: 0 auto;

          display: flex;

          align-items: flex-end;

          gap: 8px;

          min-height: 58px;

          padding:
            7px
            8px
            7px
            14px;

          border:
            1px solid #dfe2ea;

          border-radius: 15px;

          background: #ffffff;

          box-shadow:
            0 5px 20px
            rgba(
              25,
              30,
              50,
              0.05
            );

          transition:
            all 0.2s ease;
        }


        .chat-composer:focus-within {
          border-color:
            #a5b4fc;

          box-shadow:
            0 0 0 3px
            rgba(
              99,
              102,
              241,
              0.08
            ),
            0 5px 20px
            rgba(
              25,
              30,
              50,
              0.05
            );
        }


        .chat-composer textarea {
          flex: 1;

          min-height: 40px;

          max-height: 130px;

          border: none;

          outline: none;

          resize: none;

          padding:
            10px 4px;

          background: transparent;

          font-family: inherit;

          font-size: 13px;

          color: #333846;
        }


        .chat-composer textarea::placeholder {
          color: #9ca1ae;
        }


        .send-button {
          width: 40px;
          height: 40px;

          flex-shrink: 0;

          border: none;

          border-radius: 11px;

          background:
            linear-gradient(
              135deg,
              #6366f1,
              #7c3aed
            );

          color: #ffffff;

          display: flex;

          align-items: center;

          justify-content: center;

          cursor: pointer;

          transition:
            all 0.2s ease;

          box-shadow:
            0 5px 12px
            rgba(
              99,
              102,
              241,
              0.2
            );
        }


        .send-button:hover {
          transform:
            translateY(-1px);

          box-shadow:
            0 7px 16px
            rgba(
              99,
              102,
              241,
              0.3
            );
        }


        .send-button:disabled {
          background: #d7d9e2;

          box-shadow: none;

          cursor: not-allowed;

          transform: none;
        }


        .chat-composer-note {
          max-width: 900px;

          margin:
            7px auto 0;

          text-align: center;

          color: #a1a5b1;

          font-size: 10px;
        }


        /* =========================================
           RESPONSIVE
        ========================================= */

        @media (max-width: 800px) {

          .chat-page {
            height:
              calc(100vh - 30px);

            border-radius: 12px;
          }


          .suggestions {
            grid-template-columns: 1fr;

            max-width: 400px;
          }


          .message-list {
            padding:
              22px
              15px;
          }


          .chat-composer-area {
            padding:
              10px
              12px
              14px;
          }


          .chat-topbar {
            padding: 0 15px;
          }


          .new-chat {
            padding: 8px;
          }


          .new-chat span {
            display: none;
          }


          .message-body {
            max-width:
              calc(
                100vw - 100px
              );
          }

        }

      `}</style>

      <div className="chat-page">
        {/* =========================================
            HEADER
        ========================================= */}

        <div className="chat-topbar">
          <div className="chat-title">
            <div className="chat-ai-icon">
              <Sparkles size={20} />
            </div>

            <div>
              <h1>AI Teaching Assistant</h1>

              <div className="chat-status">
                <span className="chat-status-dot" />
                Ready to help you learn
              </div>
            </div>
          </div>

          <button className="new-chat" onClick={startNewChat} type="button">
            <Plus size={16} />

            <span>New Chat</span>
          </button>
        </div>

        {/* =========================================
            MESSAGES
        ========================================= */}

        <div className="chat-messages">
          {messages.length === 0 ? (
            <div className="chat-empty">
              <div className="chat-empty-icon">
                <Sparkles size={32} />
              </div>

              <h2>How can I help you learn?</h2>

              <p className="chat-empty-description">
                Ask questions about your DSA lectures, algorithms, concepts, or
                course material. I'll help you find the relevant content.
              </p>

              <div className="suggestions">
                <button
                  className="suggestion-card"
                  onClick={() => useSuggestion("What is binary search?")}
                  type="button"
                >
                  <BookOpen size={17} />

                  <span>What is binary search?</span>
                </button>

                <button
                  className="suggestion-card"
                  onClick={() =>
                    useSuggestion("What topics are covered in this lecture?")
                  }
                  type="button"
                >
                  <BookOpen size={17} />

                  <span>What topics are covered in this lecture?</span>
                </button>

                <button
                  className="suggestion-card"
                  onClick={() => useSuggestion("Explain linked lists")}
                  type="button"
                >
                  <BookOpen size={17} />

                  <span>Explain linked lists</span>
                </button>
              </div>
            </div>
          ) : (
            <div className="message-list">
              {messages.map((message, index) => (
                <div
                  key={index}
                  className={
                    message.role === "user"
                      ? "chat-message chat-message-user"
                      : "chat-message chat-message-ai"
                  }
                >
                  {/* AI AVATAR */}

                  {message.role === "assistant" && (
                    <div className={"message-avatar " + "message-avatar-ai"}>
                      <Sparkles size={17} />
                    </div>
                  )}

                  {/* MESSAGE */}

                  <div className="message-body">
                    <div className="message-name">
                      {message.role === "user"
                        ? "You"
                        : "AI Teaching Assistant"}
                    </div>

                    <div
                      className={
                        message.role === "user"
                          ? "message-text user-bubble"
                          : message.isError
                            ? "message-text ai-error"
                            : "message-text ai-response"
                      }
                    >
                      {message.content || "No response received."}
                    </div>
                  </div>

                  {/* USER AVATAR */}

                  {message.role === "user" && (
                    <div className={"message-avatar " + "message-avatar-user"}>
                      <User size={17} />
                    </div>
                  )}
                </div>
              ))}

              {/* ===================================
                  TYPING
              =================================== */}

              {loading && (
                <div className={"chat-message " + "chat-message-ai"}>
                  <div className={"message-avatar " + "message-avatar-ai"}>
                    <Sparkles size={17} />
                  </div>

                  <div className="message-body">
                    <div className="message-name">AI Teaching Assistant</div>

                    <div className="ai-response">
                      <div className="typing">
                        <span />
                        <span />
                        <span />
                      </div>
                    </div>
                  </div>
                </div>
              )}

              <div ref={messagesEndRef} />
            </div>
          )}
        </div>

        {/* =========================================
            INPUT
        ========================================= */}

        <div className="chat-composer-area">
          <div className="chat-composer">
            <textarea
              ref={textareaRef}
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={"Ask anything about your course..."}
              rows={1}
              disabled={loading}
            />

            <button
              className="send-button"
              onClick={sendMessage}
              disabled={loading || !question.trim()}
              type="button"
            >
              <Send size={18} />
            </button>
          </div>

          <p className="chat-composer-note">
            Press Enter to send · Shift + Enter for a new line
          </p>
        </div>
      </div>
    </>
  );
}

export default Chat;
