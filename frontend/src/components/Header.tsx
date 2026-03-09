'use client';

interface HeaderProps {
    activeView: 'chat' | 'admin';
    onViewChange: (view: 'chat' | 'admin') => void;
}

export default function Header({ activeView, onViewChange }: HeaderProps) {
    return (
        <header className="header">
            <div className="logo">
                <div className="logo-icon">
                    <svg viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <rect x="4" y="6" width="20" height="26" rx="2" fill="rgba(200,134,10,0.15)" stroke="rgba(200,134,10,0.5)" strokeWidth="1.5" />
                        <rect x="8" y="4" width="20" height="26" rx="2" fill="rgba(200,134,10,0.1)" stroke="rgba(200,134,10,0.35)" strokeWidth="1.5" />
                        <rect x="12" y="2" width="20" height="26" rx="2" fill="rgba(200,134,10,0.2)" stroke="rgba(200,134,10,0.6)" strokeWidth="1.5" />
                        <line x1="16" y1="9" x2="28" y2="9" stroke="rgba(200,134,10,0.6)" strokeWidth="1" />
                        <line x1="16" y1="13" x2="28" y2="13" stroke="rgba(200,134,10,0.4)" strokeWidth="1" />
                        <line x1="16" y1="17" x2="24" y2="17" stroke="rgba(200,134,10,0.4)" strokeWidth="1" />
                        <circle cx="28" cy="24" r="6" fill="#1a1208" stroke="rgba(200,134,10,0.7)" strokeWidth="1.5" />
                        <path d="M25.5 24l1.5 1.5L30 22" stroke="rgba(200,134,10,0.9)" strokeWidth="1.2" strokeLinecap="round" />
                    </svg>
                </div>
                <div>
                    <div className="logo-text">Thư <span>Viện</span> AI</div>
                    <div className="logo-sub">Book Intelligence Agent</div>
                </div>
            </div>

            <div className="header-nav">
                <button
                    className={`nav-btn ${activeView === 'chat' ? 'active' : ''}`}
                    onClick={() => onViewChange('chat')}
                >
                    Chat
                </button>
                <button
                    className={`nav-btn ${activeView === 'admin' ? 'active' : ''}`}
                    onClick={() => onViewChange('admin')}
                >
                    Admin
                </button>
            </div>

            <div className="header-status">
                <div className="status-pill"><div className="status-dot"></div> Agent Online</div>
                <div className="status-pill" style={{ color: 'rgba(200,134,10,0.8)' }}>⚡ RAG Active</div>
                <div className="status-pill">🔒 Guardrails</div>
            </div>
        </header>
    );
}
