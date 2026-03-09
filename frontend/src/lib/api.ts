import type { Book, ChatRequest, MetricsSummary, HealthStatus, SessionInfo } from './types';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8058';

async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
    const res = await fetch(`${API_BASE}${path}`, {
        ...options,
        headers: {
            'Content-Type': 'application/json',
            ...options?.headers,
        },
    });
    if (!res.ok) {
        throw new Error(`API error ${res.status}: ${await res.text()}`);
    }
    return res.json();
}

export async function fetchBooks(limit = 50): Promise<Book[]> {
    const data = await apiFetch<{ books: Book[]; total: number }>(`/books?limit=${limit}`);
    return data.books;
}

export async function fetchGenres(): Promise<string[]> {
    const data = await apiFetch<{ genres: string[] }>('/genres');
    return data.genres;
}

export async function fetchAuthors(): Promise<{ name: string }[]> {
    const data = await apiFetch<{ authors: { name: string }[] }>('/authors');
    return data.authors;
}

export async function fetchMetrics(): Promise<{ summary: MetricsSummary }> {
    return apiFetch<{ summary: MetricsSummary }>('/metrics');
}

export async function fetchHealth(): Promise<HealthStatus> {
    return apiFetch<HealthStatus>('/health');
}

export async function fetchStats(): Promise<{
    books: number;
    vector_chunks: number;
    genres: string[];
    authors: { name: string }[];
}> {
    return apiFetch('/stats');
}

export async function uploadFile(file: File, adminPassword: string): Promise<{ status: string; filename: string }> {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('admin_password', adminPassword);

    const res = await fetch(`${API_BASE}/admin/upload`, {
        method: 'POST',
        body: formData,
    });
    if (!res.ok) throw new Error(`Upload failed: ${res.status}`);
    return res.json();
}

// ── Session Management ──

export async function fetchSessions(limit = 50): Promise<SessionInfo[]> {
    const data = await apiFetch<{ sessions: SessionInfo[]; count: number }>(`/chat/sessions?limit=${limit}`);
    return data.sessions;
}

export async function fetchSessionHistory(sessionId: string, limit = 50): Promise<{ role: string; content: string; created_at: string }[]> {
    const data = await apiFetch<{ messages: { role: string; content: string; created_at: string }[] }>(
        `/chat/sessions/${sessionId}?limit=${limit}`
    );
    return data.messages;
}

export async function deleteSession(sessionId: string): Promise<void> {
    await apiFetch(`/chat/sessions/${sessionId}`, { method: 'DELETE' });
}

// ── Streaming Chat (SSE) ──

export interface StreamChatCallbacks {
    onToken: (text: string) => void;
    onSources: (sources: Record<string, unknown>[]) => void;
    onTools: (tools: string[]) => void;
    onToolCall: (tool: string, round: number) => void;
    onStatus: (status: string, message: string) => void;
    onSession: (sessionId: string) => void;
    onDone: (data: Record<string, unknown>) => void;
    onError: (error: string) => void;
}

export async function streamChat(
    request: ChatRequest,
    callbacks: StreamChatCallbacks,
    signal?: AbortSignal,
): Promise<void> {
    const res = await fetch(`${API_BASE}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(request),
        signal,
    });

    if (!res.ok) {
        throw new Error(`API error ${res.status}: ${await res.text()}`);
    }

    const reader = res.body?.getReader();
    if (!reader) throw new Error('No response body');

    const decoder = new TextDecoder();
    let buffer = '';

    while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        let currentEvent = '';
        for (const line of lines) {
            if (line.startsWith('event: ')) {
                currentEvent = line.slice(7).trim();
            } else if (line.startsWith('data: ')) {
                const dataStr = line.slice(6);
                try {
                    const data = JSON.parse(dataStr);
                    switch (currentEvent) {
                        case 'token':
                            callbacks.onToken(data.text);
                            break;
                        case 'sources':
                            callbacks.onSources(data.sources);
                            break;
                        case 'tools':
                            callbacks.onTools(data.tools_used);
                            break;
                        case 'tool_call':
                            callbacks.onToolCall(data.tool, data.round);
                            break;
                        case 'status':
                            callbacks.onStatus(data.status, data.message);
                            break;
                        case 'session':
                            callbacks.onSession(data.session_id);
                            break;
                        case 'done':
                            callbacks.onDone(data);
                            break;
                        case 'error':
                            callbacks.onError(data.error);
                            break;
                    }
                } catch {
                    // Incomplete JSON, skip
                }
                currentEvent = '';
            }
        }
    }
}
