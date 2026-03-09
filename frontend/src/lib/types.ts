export interface Book {
    id: number;
    title: string;
    author: string;
    genre: string;
    published_year: number | null;
    publisher?: string;
    description?: string;
    language?: string;
    pages?: number;
    isbn?: string;
    rating?: number;
    price?: number;
    tags?: string;
    created_at?: string;
    updated_at?: string;
}

export interface Author {
    id: number;
    name: string;
    bio?: string;
    nationality?: string;
    birth_year?: number;
    notable_works?: string;
}

export interface ChatRequest {
    message: string;
    session_id?: string;
}

export interface ChatSource {
    book_id?: number;
    title?: string;
    author?: string;
    genre?: string;
    score?: number;
}

export interface ChatResponse {
    message: string;
    session_id: string;
    sources: ChatSource[];
    tools_used: string[];
    metadata: Record<string, unknown>;
}

export interface MetricsSummary {
    total_requests: number;
    avg_latency_ms: number;
    max_latency_ms: number;
    min_latency_ms: number;
    error_rate: number;
    tool_usage: Record<string, number>;
    guardrail_triggers: Record<string, number>;
    unique_sessions: number;
}

export interface HealthStatus {
    status: string;
    database: boolean;
    vector_store: boolean;
    llm_connection: boolean;
}

// UI-specific types
export interface BookDisplay {
    id: number;
    title: string;
    author: string;
    year: string;
    genre: string;
    emoji: string;
    desc: string;
    cover: string;
    rating: string;
    spineColor: string;
}

export interface ChatMessage {
    id: string;
    role: 'user' | 'ai';
    text: string;
    books?: BookDisplay[];
    tool?: string;
    isGuardrail?: boolean;
    timestamp: string;
    attachments?: FileAttachment[];
    isStreaming?: boolean;
    statusText?: string;
}

export interface FileAttachment {
    name: string;
    size: number;
    type: string;
}

export interface SessionInfo {
    id: string;
    created_at: string;
    updated_at?: string;
    message_count: number;
    last_message_at?: string;
    preview?: string;
}
