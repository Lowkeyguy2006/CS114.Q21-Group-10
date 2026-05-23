import { useState, useRef, useEffect } from "react";
import brainLogoImg from "./assets/brain_logo.png";

const SAMPLE_TEXTS = [
  "I feel so empty and hopeless lately. Everything feels pointless and I don't know how to keep going.",
  "Failed my exam again, I'm such a failure. My parents are going to be so disappointed in me.",
  "Just had a great dinner with my family! Life is beautiful sometimes, really grateful today.",
  "Tôi không muốn tiếp tục sống nữa, mọi thứ đều vô nghĩa với tôi.",
  "I'm feeling a bit stressed about my upcoming university exam, but I will try my best.",
];

// Premium static brain logo asset loaded from assets folder
const BrainLogoIcon = () => (
  <img 
    src={brainLogoImg} 
    alt="MindWelfare Logo" 
    style={{ 
      display: "block", 
      width: "32px", 
      height: "32px", 
      objectFit: "contain" 
    }} 
  />
);

const LeavesLeftIcon = () => (
  <svg width="48" height="48" viewBox="0 0 48 48" fill="none" stroke="#10b981" strokeWidth="1.2" strokeLinecap="round" strokeLinejoin="round" className="floating-leaf leaf-left" style={{ opacity: 0.65 }}>
    {/* Upper leaf */}
    <g transform="translate(16, 16) rotate(-35) scale(0.9)">
      <path d="M 0 16 C -6 8, -6 0, 0 -8 C 6 0, 6 8, 0 16 Z" />
      <path d="M 0 16 L 0 -4" />
    </g>
    {/* Lower leaf */}
    <g transform="translate(28, 36) rotate(-65) scale(0.65)">
      <path d="M 0 16 C -6 8, -6 0, 0 -8 C 6 0, 6 8, 0 16 Z" />
      <path d="M 0 16 L 0 -4" />
    </g>
  </svg>
);

const LeavesRightIcon = () => (
  <svg width="48" height="48" viewBox="0 0 48 48" fill="none" stroke="#10b981" strokeWidth="1.2" strokeLinecap="round" strokeLinejoin="round" className="floating-leaf leaf-right" style={{ opacity: 0.65 }}>
    {/* Upper leaf */}
    <g transform="translate(32, 16) rotate(35) scale(0.9)">
      <path d="M 0 16 C -6 8, -6 0, 0 -8 C 6 0, 6 8, 0 16 Z" />
      <path d="M 0 16 L 0 -4" />
    </g>
    {/* Lower leaf */}
    <g transform="translate(20, 36) rotate(65) scale(0.65)">
      <path d="M 0 16 C -6 8, -6 0, 0 -8 C 6 0, 6 8, 0 16 Z" />
      <path d="M 0 16 L 0 -4" />
    </g>
  </svg>
);

const WelfareLeafIcon = () => (
  <svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="#10b981" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" className="welfare-leaf">
    {/* Curved stem */}
    <path d="M 4 16 C 8 12, 10 8, 12 4" />
    {/* Leaf */}
    <g transform="translate(12, 4) rotate(45) scale(0.45)">
      <path d="M 0 16 C -6 8, -6 0, 0 -8 C 6 0, 6 8, 0 16 Z" />
      <path d="M 0 16 L 0 -4" />
    </g>
  </svg>
);

const MenuIcon = () => (
  <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <line x1="4" y1="12" x2="20" y2="12"></line>
    <line x1="4" y1="6" x2="20" y2="6"></line>
    <line x1="4" y1="18" x2="20" y2="18"></line>
  </svg>
);

const CloseIcon = () => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
    <line x1="18" y1="6" x2="6" y2="18"></line>
    <line x1="6" y1="6" x2="18" y2="18"></line>
  </svg>
);

const BotAvatarIcon = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M12 8V4H8" />
    <rect width="16" height="12" x="4" y="8" rx="2" />
    <path d="M9 13h.01" />
    <path d="M15 13h.01" />
    <path d="M9 17h6" />
  </svg>
);

const UserAvatarIcon = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2" />
    <circle cx="12" cy="7" r="4" />
  </svg>
);

const SendIcon = () => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
    <line x1="22" y1="2" x2="11" y2="13"></line>
    <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
  </svg>
);

const ChevronDownIcon = () => (
  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" className="dropdown-arrow-svg">
    <polyline points="6 9 12 15 18 9"></polyline>
  </svg>
);

function RiskBar({ prob, level }) {
  const pct = Math.round(prob * 100);
  
  const colors = {
    Normal: "#16a34a",
    Mild: "#ca8a04",
    Moderate: "#ea580c",
    Severe: "#dc2626"
  };
  
  const labels = {
    Normal: "Normal",
    Mild: "Mild",
    Moderate: "Moderate",
    Severe: "Severe"
  };
  
  const color = colors[level] || "#0284c7";
  const label = labels[level] || "Unknown";

  return (
    
    <div style={{ marginTop: 12 }}>
      
      <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 12, fontFamily: "var(--font-sans)", fontSize: 10.5 }}>
        <span style={{ fontWeight: 700, color: "#64748b", letterSpacing: '0.04em' }}>
          MODEL NAME:
        </span>
        <span style={{ 
          background: "#f1f5f9", border: "1px solid #cbd5e1", color: "#334155",
          borderRadius: 100, padding: "3px 10px", fontSize: 11, fontWeight: 600 
        }}>
          SVM
        </span>
      </div>

      <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 6, fontFamily: "var(--font-sans)", fontSize: 11 }}>
        <span style={{ color: "#64748b", fontWeight: 600, letterSpacing: "0.03em" }}>RISK LEVEL</span>
        <span style={{ color, fontWeight: 700 }}>{label} — {pct}%</span>
      </div>
      <div style={{ background: "#f3f4f6", borderRadius: 6, height: 8, overflow: "hidden", border: "1px solid #e5e7eb" }}>
        <div style={{
          height: "100%", width: `${pct}%`, background: color,
          borderRadius: 6, transition: "width 1s cubic-bezier(0.4,0,0.2,1)",
          boxShadow: `0 0 8px ${color}33`
        }} />
      </div>
    </div>
  );
}

function TagPill({ tag }) {
  const colors = {
    "School/Grade": { bg: "#e6f7f0", border: "rgba(16, 185, 129, 0.2)", text: "#10b981", label: "School/Grade" },
    "Family/Love": { bg: "#f5f3ff", border: "rgba(124, 58, 237, 0.2)", text: "#7c3aed", label: "Family/Love" },
    "Money/Bet": { bg: "#fffbeb", border: "rgba(217, 119, 6, 0.2)", text: "#d97706", label: "Money/Bet" },
    "General/Others": { bg: "#f9fafb", border: "rgba(107, 114, 128, 0.2)", text: "#6b7280", label: "General/Others" },
    default: { bg: "#f9fafb", border: "rgba(107, 114, 128, 0.2)", text: "#6b7280", label: tag }
  };
  const c = colors[tag] || colors.default;
  return (
    <span style={{
      background: c.bg, border: `1px solid ${c.border}`, color: c.text,
      borderRadius: 100, padding: "3px 10px", fontSize: 11,
      fontFamily: "var(--font-sans)", fontWeight: 600, letterSpacing: "0.01em"
    }}>
      {c.label}
    </span>
  );
}

function PulsingDot() {
  return (
    <span style={{ display: "inline-flex", alignItems: "center", gap: 5 }}>
      {[0, 1, 2].map(i => (
        <span key={i} style={{
          width: 6, height: 6, borderRadius: "50%", background: "#a7f3d0",
          animation: `pulse 1.2s ease-in-out ${i * 0.2}s infinite`
        }} />
      ))}
    </span>
  );
}

export default function App() {
  const [messages, setMessages] = useState([
    {
      id: "welcome",
      sender: "bot",
      text: "Hello! I’m MindWelfare, your companion for mental well-being support. How are you feeling today? Feel free to share with me — I’m always here to listen and support you along the way.",
      detection: null
    }
  ]);
  const [inputText, setInputText] = useState("");
  const [modelName, setModelName] = useState("qwen");
  const [loading, setLoading] = useState(false);
  const [sessionId] = useState(() => Math.random().toString(36).substring(7));
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const chatEndRef = useRef(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const handleSend = async (textToSend) => {
    const text = (textToSend || inputText).trim();
    if (!text) return;

    if (!textToSend) setInputText("");

    const userMsgId = Date.now().toString();
    setMessages(prev => [...prev, {
      id: userMsgId,
      sender: "user",
      text
    }]);

    setLoading(true);

    try {
      const res = await fetch("http://127.0.0.1:8000/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_id: sessionId,
          message: text,
          model_name: modelName
        })
      });

      if (!res.ok) throw new Error("Failed to contact server");
      const data = await res.json();

      setMessages(prev => [...prev, {
        id: Date.now().toString(),
        sender: "bot",
        text: data.response,
        detection: {
          level: data.detection.level,
          tag: data.detection.tag,
          probability: data.detection.probability,
          include_hotline: data.detection.include_hotline
        }
      }]);
    } catch (err) {
      setMessages(prev => [...prev, {
        id: Date.now().toString(),
        sender: "bot",
        text: "Rất tiếc, kết nối đến máy chủ hỗ trợ tâm lý thất bại. Vui lòng đảm bảo rằng Backend Python của bạn đã được khởi chạy thành công.",
        detection: null,
        isError: true
      }]);
    } finally {
      setLoading(false);
    }
  };

  const handleSampleClick = (sample) => {
    handleSend(sample);
  };

  return (
    <>
      {/* Sidebar Overlay */}
      <div 
        className={`sidebar-overlay ${sidebarOpen ? 'active' : ''}`}
        onClick={() => setSidebarOpen(false)}
      />

      {/* Sidebar slide-out menu drawer */}
      <div className={`sidebar ${sidebarOpen ? 'open' : ''}`}>
        <div className="sidebar-header">
          <h2 className="sidebar-title">Mẫu Thử Nghiệm</h2>
          <button className="sidebar-close-btn" onClick={() => setSidebarOpen(false)}>
            <CloseIcon />
          </button>
        </div>
        <div className="sidebar-content">
          <p className="sidebar-desc">
            Dưới đây là các ví dụ thực tế dùng để thử nghiệm mô hình phân loại ML và nhận phản hồi tương thích từ Companion. Hãy nhấp vào một mẫu để gửi ngay.
          </p>
          <div className="sidebar-list">
            {SAMPLE_TEXTS.map((s, i) => (
              <button
                key={i}
                className="sidebar-pill-btn"
                title={s}
                onClick={() => {
                  handleSampleClick(s);
                  setSidebarOpen(false);
                }}
              >
                Mẫu {i + 1}: "{s.substring(0, 40)}..."
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Header Container with Aurora meshes */}
      <header className="aurora-header">
        <div className="aurora-bg">
          <div className="aurora-blob blob-1"></div>
          <div className="aurora-blob blob-2"></div>
          <div className="aurora-blob blob-3"></div>
          <div className="aurora-blob blob-4"></div>
        </div>

        <div className="header-content">
          <div className="header-top-row">
            {/* Left slide menu button */}
            <button className="hamburger-btn" onClick={() => setSidebarOpen(true)} title="Xem các mẫu thử nghiệm">
              <MenuIcon />
            </button>

            {/* Premium Branding logo section */}
            <div className="brand-section">
              <LeavesLeftIcon />
              <LeavesRightIcon />
              <div className="logo-box">
                <BrainLogoIcon />
              </div>
              <h1 className="brand-title">
                Mind
                <span className="brand-welfare-wrap">
                  Welfare
                  <WelfareLeafIcon />
                </span>
              </h1>
              <p className="brand-subtitle">Accessible mental well-being for everyone</p>
            </div>

            {/* Balanced spacing block */}
            <div style={{ width: 38 }} />
          </div>
        </div>
      </header>

      {/* Chat application body */}
      <main className="main-content">
        <div className="chat-container">
          {messages.map((msg) => {
            const isBot = msg.sender === "bot";
            return (
              <div key={msg.id} className={`msg-row ${isBot ? 'bot' : 'user'}`}>
                {/* Avatar */}
                <div className={`avatar-circle ${isBot ? 'bot' : 'user'}`}>
                  {isBot ? <BotAvatarIcon /> : <UserAvatarIcon />}
                </div>

                {/* Bubble Container */}
                <div className={`bubble-container ${isBot ? 'bot' : 'user'}`}>
                  <span className={`role-label ${isBot ? 'bot' : 'user'}`}>
                    {isBot ? "MINDWELFARE AI" : "USER"}
                  </span>

                  {/* Chat bubble itself */}
                  <div className={`bubble ${isBot ? (msg.isError ? 'bot error' : 'bot') : 'user'}`} style={msg.isError ? { backgroundColor: '#fef2f2', borderColor: '#fca5a5' } : {}}>
                    {msg.text}

                    {/* ML prediction panel inside bot message */}
                    {isBot && msg.detection && (
                      <div className="ml-panel">
                        <div style={{ display: "flex", alignItems: "center", gap: 10, flexWrap: "wrap", marginBottom: 6 }}>
                          <span style={{ fontFamily: "var(--font-sans)", fontSize: 10.5, fontWeight: 700, color: "#64748b", letterSpacing: '0.04em' }}>
                            PHÂN TÍCH TIN NHẮN:
                          </span>
                          <TagPill tag={msg.detection.tag} />
                        </div>

                        {/* Interactive Risk indicator */}
                        <RiskBar prob={msg.detection.probability} level={msg.detection.level} />

                        {/* High risk emergency assistance */}
                        {msg.detection.include_hotline && (
                          <div style={{
                            marginTop: 14, padding: "12px 16px", background: "#fef2f2",
                            border: "1px solid #fca5a5", borderRadius: 10, color: "#991b1b",
                            fontSize: 12, lineHeight: 1.6, display: "flex", flexDirection: "column", gap: 6
                          }}>
                            <div style={{ fontWeight: 800, display: "flex", alignItems: "center", gap: 6 }}>
                              ⚠️ CẢNH BÁO NGUY CƠ TÂM LÝ CAO
                            </div>
                            <div>
                              Bạn đang phải trải qua cảm giác cực kỳ nặng nề. Vui lòng liên hệ ngay với 
                              <strong style={{ color: "#dc2626", margin: "0 4px", fontWeight: 800 }}>Đường dây nóng 1800 599 920</strong> 
                              (miễn phí) hoặc truy cập <a href="https://findahelpline.org" target="_blank" rel="noreferrer" style={{ color: "#10b981", textDecoration: "underline", fontWeight: "bold" }}>findahelpline.org</a> để nhận hỗ trợ kịp thời từ chuyên gia. Bạn không cô đơn đâu!
                            </div>
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                </div>
              </div>
            );
          })}

          {/* Loading bubble */}
          {loading && (
            <div className="msg-row bot">
              <div className="avatar-circle bot">
                <BotAvatarIcon />
              </div>
              <div className="bubble-container">
                <span className="role-label bot">MINDWELFARE AI</span>
                <div className="bubble bot" style={{ display: "flex", alignItems: "center", gap: 12 }}>
                  <PulsingDot />
                  <span style={{ color: "#64748b" }}>MindWelfare đang phân tích và soạn câu trả lời...</span>
                </div>
              </div>
            </div>
          )}

          <div ref={chatEndRef} />
        </div>
      </main>

      {/* Floating Bottom Input Bar & warning footer */}
      <div className="bottom-floating-pane">
        <div className="input-floating-bar">
          <input
            type="text"
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleSend()}
            placeholder="Share your thoughts here..."
            disabled={loading}
            className="input-field"
          />

          {/* Integrated Model selector dropdown */}
          <div className="dropdown-wrapper">
            <select
              value={modelName}
              onChange={(e) => setModelName(e.target.value)}
              className="model-dropdown-pill"
            >
              <option value="qwen">Qwen 2.5</option>
              <option value="gemini">Gemini 3.5 Flash</option>
              <option value="miniMax">MiniMax SynLogic Mix 3</option>
            </select>
            <ChevronDownIcon />
          </div>

          {/* Send Button */}
          <button
            onClick={() => handleSend()}
            disabled={loading || !inputText.trim()}
            className="btn-send-circle"
            title="Gửi tin nhắn"
          >
            <SendIcon />
          </button>
        </div>

        {/* Footer legal warning disclaimer */}
        <div className="footer-text">
          You are chatting with AI Therapist. AI can make mistakes. This is not a medical advice.
        </div>
      </div>
    </>
  );
}
