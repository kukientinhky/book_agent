'use client';

import { useRef, useEffect } from 'react';
import type { ChatMessage, BookDisplay, FileAttachment } from '@/lib/types';

interface ChatAreaProps {
    inputValue: string;
    onSetInput: (val: string) => void;
    messages: ChatMessage[];
    onSendMessage: (text: string) => void;
    isLoading: boolean;
    isStreaming: boolean;
    onStop: () => void;
    attachedFiles: File[];
    onAttachFiles: (files: File[]) => void;
    onRemoveFile: (index: number) => void;
}

const QUICK_PROMPTS = [
    { icon: '🌾', text: 'Recommend a Vietnamese village classic', msg: 'Recommend me a classic Vietnamese novel about village life' },
    { icon: '📖', text: 'Summarize "Số Đỏ" for me', msg: 'Summarize the book Số Đỏ by Vũ Trọng Phụng' },
    { icon: '✍️', text: 'Top Vietnamese authors of the 20th century', msg: 'Who are the most influential Vietnamese authors of the 20th century?' },
    { icon: '💛', text: 'Books for an emotional reader', msg: 'I like emotional stories. What should I read?' },
];

const ACCEPT_FILE_TYPES = '.pdf,.csv,.docx,.doc,.txt,.md,.xlsx,.xls';

export default function ChatArea({
    inputValue,
    onSetInput,
    messages,
    onSendMessage,
    isLoading,
    isStreaming,
    onStop,
    attachedFiles,
    onAttachFiles,
    onRemoveFile,
}: ChatAreaProps) {
    const chatRef = useRef<HTMLDivElement>(null);
    const textareaRef = useRef<HTMLTextAreaElement>(null);
    const fileInputRef = useRef<HTMLInputElement>(null);

    useEffect(() => {
        if (chatRef.current) {
            chatRef.current.scrollTop = chatRef.current.scrollHeight;
        }
    }, [messages, isLoading, isStreaming]);

    const handleSend = () => {
        const text = inputValue.trim();
        if (!text || isLoading || isStreaming) return;
        onSendMessage(text);
        onSetInput('');
        if (textareaRef.current) {
            textareaRef.current.style.height = 'auto';
        }
    };

    const handleKeyDown = (e: React.KeyboardEvent) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSend();
        }
    };

    const autoResize = (el: HTMLTextAreaElement) => {
        el.style.height = 'auto';
        el.style.height = Math.min(el.scrollHeight, 140) + 'px';
    };

    const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
        const files = e.target.files;
        if (files && files.length > 0) {
            onAttachFiles(Array.from(files));
        }
        // Reset so same file can be re-selected
        e.target.value = '';
    };

    const formatFileSize = (bytes: number): string => {
        if (bytes < 1024) return `${bytes}B`;
        if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)}KB`;
        return `${(bytes / (1024 * 1024)).toFixed(1)}MB`;
    };

    const showWelcome = messages.length === 0;
    const canSend = inputValue.trim().length > 0 && !isLoading && !isStreaming;

    return (
        <main className="chat-area">
            <div className="chat-messages" ref={chatRef}>
                {showWelcome ? (
                    <div className="welcome">
                        <div className="welcome-ornament">📚</div>
                        <h1 className="welcome-title">Hỏi gì về <em>sách</em> cũng được</h1>
                        <p className="welcome-sub">Your AI-powered Vietnamese book guide. Ask about summaries, authors, genres, or get personalized recommendations.</p>
                        <div className="quick-prompts">
                            {QUICK_PROMPTS.map((qp, i) => (
                                <div key={i} className="quick-prompt" onClick={() => { onSetInput(qp.msg); }}>
                                    <span className="prompt-icon">{qp.icon}</span>
                                    <div className="prompt-text">{qp.text}</div>
                                </div>
                            ))}
                        </div>
                    </div>
                ) : (
                    <>
                        {messages.map((msg) => (
                            <div key={msg.id} className={`msg ${msg.role === 'user' ? 'msg-user' : ''}`}>
                                <div className={`msg-avatar ${msg.role === 'ai' ? 'avatar-ai' : 'avatar-user'}`}>
                                    {msg.role === 'ai' ? 'B' : 'U'}
                                </div>
                                <div className={`msg-bubble ${msg.role === 'ai' ? 'bubble-ai' : 'bubble-user'}`}>
                                    {msg.tool && (
                                        <div className="tool-indicator">
                                            <span>⚙</span>
                                            <span className="tool-badge">{msg.tool}</span>
                                            <span>tool used</span>
                                        </div>
                                    )}
                                    {/* Real-time processing status */}
                                    {msg.isStreaming && msg.statusText && !msg.text && (
                                        <div className="status-indicator">
                                            <span>{msg.statusText}</span>
                                        </div>
                                    )}
                                    {/* Show attached files in user messages */}
                                    {msg.attachments && msg.attachments.length > 0 && (
                                        <div className="msg-attachments">
                                            {msg.attachments.map((f, i) => (
                                                <div key={i} className="attachment-chip readonly">
                                                    <span className="attachment-icon">📄</span>
                                                    <span className="attachment-name">{f.name}</span>
                                                </div>
                                            ))}
                                        </div>
                                    )}
                                    <div dangerouslySetInnerHTML={{ __html: formatMessage(msg.text) }} />
                                    {msg.isStreaming && <span className="streaming-cursor">▊</span>}
                                    {msg.books && msg.books.length > 0 && (
                                        <div>
                                            {msg.books.map((book, bi) => (
                                                <div key={bi} className="book-card-inline">
                                                    <div className="book-cover-mini" style={{ background: `linear-gradient(135deg, ${book.spineColor}, ${book.spineColor}dd)` }}>
                                                        {book.emoji}
                                                    </div>
                                                    <div className="book-card-details">
                                                        <div className="bcd-title">{book.title}</div>
                                                        <div className="bcd-author">{book.author} · {book.year}</div>
                                                        <div className="bcd-desc">{book.desc}</div>
                                                        <div className="bcd-tags">
                                                            <span className="bcd-tag">{book.genre}</span>
                                                            <span className="bcd-tag">★ {book.rating}</span>
                                                        </div>
                                                    </div>
                                                </div>
                                            ))}
                                        </div>
                                    )}
                                    <div className="msg-meta">{msg.timestamp}</div>
                                </div>
                            </div>
                        ))}
                        {isLoading && !isStreaming && (
                            <div className="msg">
                                <div className="msg-avatar avatar-ai">B</div>
                                <div className="msg-bubble bubble-ai">
                                    <div className="typing">
                                        <div className="typing-dot" />
                                        <div className="typing-dot" />
                                        <div className="typing-dot" />
                                    </div>
                                </div>
                            </div>
                        )}
                    </>
                )}
            </div>

            <div className="input-area">
                {/* Attached files chips */}
                {attachedFiles.length > 0 && (
                    <div className="attachments-bar">
                        {attachedFiles.map((f, i) => (
                            <div key={i} className="attachment-chip">
                                <span className="attachment-icon">📄</span>
                                <span className="attachment-name">{f.name}</span>
                                <span className="attachment-size">{formatFileSize(f.size)}</span>
                                <button className="attachment-remove" onClick={() => onRemoveFile(i)}>✕</button>
                            </div>
                        ))}
                    </div>
                )}


                <div className="input-row">
                    <textarea
                        ref={textareaRef}
                        className="chat-input"
                        placeholder="Ask about books, authors, genres..."
                        value={inputValue}
                        onChange={(e) => { onSetInput(e.target.value); autoResize(e.target); }}
                        onKeyDown={handleKeyDown}
                        rows={1}
                        disabled={isStreaming}
                    />
                    {isStreaming ? (
                        <button className="stop-btn" onClick={onStop} title="Stop generating">
                            ■
                        </button>
                    ) : (
                        <button className="send-btn" onClick={handleSend} disabled={!canSend}>
                            ➤
                        </button>
                    )}
                </div>
                <div className="input-hint">⏎ Enter to send · Shift+Enter for new line · 7 tools available</div>
            </div>
        </main>
    );
}

function formatMessage(text: string): string {
    // Simple markdown-like formatting
    let html = text
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        .replace(/`(.*?)`/g, '<code>$1</code>')
        .replace(/\n/g, '<br/>');
    return html;
}
