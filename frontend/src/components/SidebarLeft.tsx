'use client';

import type { SessionInfo } from '@/lib/types';

interface SidebarLeftProps {
    sessions: SessionInfo[];
    currentSessionId: string | null;
    onNewChat: () => void;
    onSwitchSession: (sessionId: string) => void;
    onDeleteSession: (sessionId: string) => void;
}

function formatDate(dateStr?: string): string {
    if (!dateStr) return '';
    try {
        const d = new Date(dateStr);
        const now = new Date();
        const diff = now.getTime() - d.getTime();
        const mins = Math.floor(diff / 60000);
        if (mins < 1) return 'Just now';
        if (mins < 60) return `${mins}m ago`;
        const hours = Math.floor(mins / 60);
        if (hours < 24) return `${hours}h ago`;
        const days = Math.floor(hours / 24);
        if (days < 7) return `${days}d ago`;
        return d.toLocaleDateString('vi-VN', { day: '2-digit', month: '2-digit' });
    } catch {
        return '';
    }
}

function truncateId(id: string): string {
    // Show first user message preview or just session id
    if (id.startsWith('web-')) return `Chat ${id.slice(4, 8)}`;
    return `Chat ${id.slice(0, 6)}`;
}

export default function SidebarLeft({
    sessions,
    currentSessionId,
    onNewChat,
    onSwitchSession,
    onDeleteSession,
}: SidebarLeftProps) {
    return (
        <aside className="sidebar-left">
            <div className="sidebar-section" style={{ paddingBottom: 12 }}>
                <div className="sidebar-label">Conversations</div>
                <button className="new-chat-btn" onClick={onNewChat}>
                    <span>＋</span> New Chat
                </button>
            </div>

            <div className="session-list">
                {sessions.length === 0 ? (
                    <div className="empty-sessions">
                        <div className="empty-icon">💬</div>
                        <div className="empty-text">No conversations yet</div>
                        <div className="empty-sub">Start a new chat to begin</div>
                    </div>
                ) : (
                    sessions.map((s) => (
                        <div
                            key={s.id}
                            className={`session-item ${s.id === currentSessionId ? 'active' : ''}`}
                            onClick={() => onSwitchSession(s.id)}
                        >
                            <div className="session-icon">💬</div>
                            <div className="session-info">
                                <div className="session-title">
                                    {s.preview || truncateId(s.id)}
                                </div>
                                <div className="session-meta">
                                    <span>{s.message_count} messages</span>
                                    <span>·</span>
                                    <span>{formatDate(s.last_message_at || s.created_at)}</span>
                                </div>
                            </div>
                            <button
                                className="session-delete"
                                onClick={(e) => {
                                    e.stopPropagation();
                                    onDeleteSession(s.id);
                                }}
                                title="Delete conversation"
                            >
                                ✕
                            </button>
                        </div>
                    ))
                )}
            </div>

            <div className="sidebar-bottom-info">
                <div className="sidebar-label">Agent Info</div>
                <div className="agent-info-grid">
                    <div className="agent-info-item">
                        <span className="agent-info-icon">🧠</span>
                        <span className="agent-info-text">GPT-4o-mini</span>
                    </div>
                    <div className="agent-info-item">
                        <span className="agent-info-icon">🔌</span>
                        <span className="agent-info-text">7 MCP Tools</span>
                    </div>
                    <div className="agent-info-item">
                        <span className="agent-info-icon">📚</span>
                        <span className="agent-info-text">RAG Active</span>
                    </div>
                    <div className="agent-info-item">
                        <span className="agent-info-icon">🛡️</span>
                        <span className="agent-info-text">Guardrails</span>
                    </div>
                </div>
            </div>
        </aside>
    );
}
