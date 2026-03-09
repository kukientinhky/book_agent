'use client';

import { useState, useEffect, useCallback, useRef } from 'react';
import Header from '@/components/Header';
import SidebarLeft from '@/components/SidebarLeft';
import ChatArea from '@/components/ChatArea';
import SidebarRight from '@/components/SidebarRight';
import AdminPanel from '@/components/AdminPanel';
import { fetchBooks, fetchSessions, fetchSessionHistory, deleteSession, streamChat } from '@/lib/api';
import type { BookDisplay, ChatMessage, SessionInfo, FileAttachment } from '@/lib/types';

const SPINE_COLORS = ['#8B4513', '#556B2F', '#8B0000', '#706040', '#4B0082', '#2E4A3E', '#705030', '#5D3A1A', '#3E2723', '#4E6B4D'];
const COVER_GRADIENTS = [
  'linear-gradient(135deg, #8B4513, #A0522D)',
  'linear-gradient(135deg, #556B2F, #6B8E23)',
  'linear-gradient(135deg, #8B0000, #CD5C5C)',
  'linear-gradient(135deg, #706040, #8B8378)',
  'linear-gradient(135deg, #4B0082, #663399)',
  'linear-gradient(135deg, #2E4A3E, #3E6B5E)',
  'linear-gradient(135deg, #705030, #A07848)',
  'linear-gradient(135deg, #5D3A1A, #8B6914)',
  'linear-gradient(135deg, #3E2723, #5D4037)',
  'linear-gradient(135deg, #4E6B4D, #6B8F6B)',
];
const EMOJIS = ['📕', '📗', '📘', '📙', '📔', '📓', '📒', '📖', '📚', '🔖'];

function makeBookDisplay(raw: any, idx: number): BookDisplay {
  return {
    id: raw.id,
    title: raw.title || 'Unknown Title',
    author: raw.author || 'Unknown Author',
    year: raw.published_year?.toString() || '—',
    genre: raw.genre || 'General',
    emoji: EMOJIS[idx % EMOJIS.length],
    desc: raw.description || 'A fascinating read about its subject.',
    cover: COVER_GRADIENTS[idx % COVER_GRADIENTS.length],
    rating: raw.rating?.toString() || '4.0',
    spineColor: SPINE_COLORS[idx % SPINE_COLORS.length],
  };
}

export default function Home() {
  const [books, setBooks] = useState<BookDisplay[]>([]);
  const [selectedBookIdx, setSelectedBookIdx] = useState<number>(0);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isStreaming, setIsStreaming] = useState(false);
  const [metrics, setMetrics] = useState({ tokens: 0, latency: '—', cost: '$0.000', cache: 0 });
  const [toast, setToast] = useState<string | null>(null);

  // View state (Chat or Admin)
  const [activeView, setActiveView] = useState<'chat' | 'admin'>('chat');

  // Session management
  const [currentSessionId, setCurrentSessionId] = useState<string>(() => 'web-' + Math.random().toString(36).slice(2, 10));
  const [sessions, setSessions] = useState<SessionInfo[]>([]);

  // File attachments
  const [attachedFiles, setAttachedFiles] = useState<File[]>([]);

  // AbortController for streaming interrupt
  const abortControllerRef = useRef<AbortController | null>(null);

  // Load books on mount
  useEffect(() => {
    fetchBooks(50).then(rawBooks => {
      setBooks(rawBooks.map((b, i) => makeBookDisplay(b, i)));
    }).catch(() => {
      setBooks([
        { id: 1, title: 'Truyện Kiều', author: 'Nguyễn Du', year: '1820', genre: 'Poetry', emoji: '📕', desc: 'Vietnam\'s greatest literary masterpiece.', cover: COVER_GRADIENTS[0], rating: '4.9', spineColor: SPINE_COLORS[0] },
        { id: 2, title: 'Số Đỏ', author: 'Vũ Trọng Phụng', year: '1936', genre: 'Satire', emoji: '📗', desc: 'A biting satire of Westernized Vietnamese society.', cover: COVER_GRADIENTS[1], rating: '4.7', spineColor: SPINE_COLORS[1] },
        { id: 3, title: 'Dế Mèn Phiêu Lưu Ký', author: 'Tô Hoài', year: '1941', genre: 'Fiction', emoji: '📘', desc: 'The adventures of a cricket, a beloved classic.', cover: COVER_GRADIENTS[2], rating: '4.6', spineColor: SPINE_COLORS[2] },
      ]);
    });
  }, []);

  // Load sessions on mount + refresh
  const refreshSessions = useCallback(async () => {
    try {
      const s = await fetchSessions(50);
      // Add preview from first chars of session if available
      setSessions(s.map(sess => ({
        ...sess,
        preview: sess.preview || undefined,
      })));
    } catch {
      // Silently fail — sessions will just be empty
    }
  }, []);

  useEffect(() => {
    refreshSessions();
  }, [refreshSessions]);

  // ── Send message with streaming ──
  const handleSendMessage = useCallback(async (text: string) => {
    // Build file attachment metadata for the user message
    const fileAttachments: FileAttachment[] = attachedFiles.map(f => ({
      name: f.name,
      size: f.size,
      type: f.type,
    }));

    const userMsg: ChatMessage = {
      id: Date.now().toString(),
      role: 'user',
      text,
      timestamp: new Date().toLocaleTimeString('en', { hour: '2-digit', minute: '2-digit' }),
      attachments: fileAttachments.length > 0 ? fileAttachments : undefined,
    };
    setMessages(prev => [...prev, userMsg]);
    setIsLoading(true);

    // Clear attachments after sending
    setAttachedFiles([]);

    const startTime = Date.now();

    // Create an AI placeholder message for streaming
    const aiMsgId = (Date.now() + 1).toString();
    const aiMsg: ChatMessage = {
      id: aiMsgId,
      role: 'ai',
      text: '',
      timestamp: new Date().toLocaleTimeString('en', { hour: '2-digit', minute: '2-digit' }),
      isStreaming: true,
    };

    // Set up AbortController
    const controller = new AbortController();
    abortControllerRef.current = controller;

    try {
      // Add empty AI message first
      setMessages(prev => [...prev, aiMsg]);
      setIsLoading(false);
      setIsStreaming(true);

      let toolsUsed: string[] = [];
      let sourcesData: Record<string, unknown>[] = [];

      await streamChat(
        { message: text, session_id: currentSessionId },
        {
          onToken: (tokenText: string) => {
            setMessages(prev =>
              prev.map(m =>
                m.id === aiMsgId
                  ? { ...m, text: m.text + tokenText }
                  : m
              )
            );
          },
          onSources: (sources) => {
            sourcesData = sources;
            // Build inline book cards from sources
            const msgBooks: BookDisplay[] = sources.map((s: any, i: number) => ({
              id: s.book_id || s.id || i,
              title: s.title || 'Book',
              author: s.author || 'Author',
              year: '—',
              genre: s.genre || 'General',
              emoji: EMOJIS[i % EMOJIS.length],
              desc: '',
              cover: COVER_GRADIENTS[i % COVER_GRADIENTS.length],
              rating: s.score?.toFixed(1) || '4.0',
              spineColor: SPINE_COLORS[i % SPINE_COLORS.length],
            }));
            if (msgBooks.length > 0) {
              setMessages(prev =>
                prev.map(m => m.id === aiMsgId ? { ...m, books: msgBooks } : m)
              );
            }
          },
          onTools: (tools) => {
            toolsUsed = tools;
            setMessages(prev =>
              prev.map(m =>
                m.id === aiMsgId
                  ? { ...m, tool: tools.join(', ') }
                  : m
              )
            );
          },
          onToolCall: (tool: string, round: number) => {
            // Show each tool call in real-time as it's detected
            setMessages(prev =>
              prev.map(m =>
                m.id === aiMsgId
                  ? {
                    ...m,
                    tool: m.tool ? `${m.tool}, ${tool}` : tool,
                    statusText: `⚙️ Called ${tool}`,
                  }
                  : m
              )
            );
          },
          onStatus: (status: string, message: string) => {
            // Show processing status (thinking, generating, etc.)
            setMessages(prev =>
              prev.map(m =>
                m.id === aiMsgId
                  ? { ...m, statusText: message }
                  : m
              )
            );
          },
          onSession: (sessionId) => {
            setCurrentSessionId(sessionId);
          },
          onDone: () => {
            const elapsed = Date.now() - startTime;
            // Mark streaming as complete
            setMessages(prev =>
              prev.map(m =>
                m.id === aiMsgId ? { ...m, isStreaming: false } : m
              )
            );
            setIsStreaming(false);

            // Update metrics
            setMessages(prev => {
              const aiMessage = prev.find(m => m.id === aiMsgId);
              const tokenEstimate = Math.round((aiMessage?.text.length || 0) / 4);
              setMetrics(met => ({
                tokens: met.tokens + tokenEstimate,
                latency: `${elapsed}ms`,
                cost: `$${((met.tokens + tokenEstimate) * 0.00001).toFixed(4)}`,
                cache: met.cache,
              }));
              return prev;
            });

            // Refresh sessions list
            refreshSessions();
          },
          onError: (error) => {
            setMessages(prev =>
              prev.map(m =>
                m.id === aiMsgId
                  ? { ...m, text: m.text || `Error: ${error}`, isStreaming: false }
                  : m
              )
            );
            setIsStreaming(false);
          },
        },
        controller.signal,
      );
    } catch (err: any) {
      if (err.name === 'AbortError') {
        // User stopped the stream
        setMessages(prev =>
          prev.map(m =>
            m.id === aiMsgId ? { ...m, isStreaming: false } : m
          )
        );
        showToast('⏹ Response stopped');
      } else {
        const errMsg: ChatMessage = {
          id: (Date.now() + 2).toString(),
          role: 'ai',
          text: `Sorry, I encountered an error: ${err.message}. Please make sure the backend is running.`,
          timestamp: new Date().toLocaleTimeString('en', { hour: '2-digit', minute: '2-digit' }),
        };
        setMessages(prev => {
          // Remove the empty streaming message if it has no content
          const filtered = prev.filter(m => !(m.id === aiMsgId && !m.text));
          return [...filtered, errMsg];
        });
      }
      setIsLoading(false);
      setIsStreaming(false);
    } finally {
      abortControllerRef.current = null;
    }
  }, [currentSessionId, attachedFiles, refreshSessions]);

  // ── Stop streaming ──
  const handleStop = useCallback(() => {
    abortControllerRef.current?.abort();
  }, []);

  // ── Session management ──
  const handleNewChat = useCallback(() => {
    const newId = 'web-' + Math.random().toString(36).slice(2, 10);
    setCurrentSessionId(newId);
    setMessages([]);
    setAttachedFiles([]);
  }, []);

  const handleSwitchSession = useCallback(async (sessionId: string) => {
    setCurrentSessionId(sessionId);
    setMessages([]);
    setIsLoading(true);
    try {
      const history = await fetchSessionHistory(sessionId, 100);
      const loadedMessages: ChatMessage[] = history.map((msg, i) => ({
        id: `hist-${i}-${Date.now()}`,
        role: msg.role === 'user' ? 'user' : 'ai',
        text: msg.content,
        timestamp: new Date(msg.created_at).toLocaleTimeString('en', { hour: '2-digit', minute: '2-digit' }),
      }));
      setMessages(loadedMessages);
    } catch {
      showToast('Failed to load conversation history');
    } finally {
      setIsLoading(false);
    }
  }, []);

  const handleDeleteSession = useCallback(async (sessionId: string) => {
    try {
      await deleteSession(sessionId);
      setSessions(prev => prev.filter(s => s.id !== sessionId));
      if (sessionId === currentSessionId) {
        handleNewChat();
      }
      showToast('Conversation deleted');
    } catch {
      showToast('Failed to delete conversation');
    }
  }, [currentSessionId, handleNewChat]);

  // ── File attachment ──
  const handleAttachFiles = useCallback((files: File[]) => {
    setAttachedFiles(prev => [...prev, ...files]);
  }, []);

  const handleRemoveFile = useCallback((index: number) => {
    setAttachedFiles(prev => prev.filter((_, i) => i !== index));
  }, []);

  const showToast = (msg: string) => {
    setToast(msg);
    setTimeout(() => setToast(null), 3000);
  };

  const selectedBook = books[selectedBookIdx] || null;

  const handleAskAbout = () => {
    if (!selectedBook) return;
    const text = `Tell me more about "${selectedBook.title}" — themes, significance, and why I should read it.`;
    setInputValue(text);
  };

  const handleRecommendSimilar = () => {
    if (!selectedBook) return;
    const text = `Recommend books similar to "${selectedBook.title}"`;
    handleSendMessage(text);
  };

  return (
    <>
      <div className="app">
        <Header activeView={activeView} onViewChange={setActiveView} />
        {activeView === 'chat' ? (
          <>
            <SidebarLeft
              sessions={sessions}
              currentSessionId={currentSessionId}
              onNewChat={handleNewChat}
              onSwitchSession={handleSwitchSession}
              onDeleteSession={handleDeleteSession}
            />
            <ChatArea
              inputValue={inputValue}
              onSetInput={setInputValue}
              messages={messages}
              onSendMessage={handleSendMessage}
              isLoading={isLoading}
              isStreaming={isStreaming}
              onStop={handleStop}
              attachedFiles={attachedFiles}
              onAttachFiles={handleAttachFiles}
              onRemoveFile={handleRemoveFile}
            />
            <SidebarRight
              onAskAbout={(title: string) => {
                setInputValue(`Tell me about "${title}" — themes, significance, and why I should read it.`);
              }}
            />
          </>
        ) : (
          <AdminPanel />
        )}
      </div>
      {toast && (
        <div className={`toast ${toast ? 'show' : ''}`}>
          {toast}
        </div>
      )}
    </>
  );
}
