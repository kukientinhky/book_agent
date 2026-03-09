'use client';

import { useState, useRef, useEffect, useCallback } from 'react';
import { uploadFile, fetchBooks } from '@/lib/api';
import type { Book } from '@/lib/types';

const ACCEPT_FILE_TYPES = '.csv,.pdf,.docx,.doc,.txt,.md,.xlsx,.xls';
const ADMIN_PASSWORD_KEY = 'bookwise_admin_password';

interface UploadResult {
    filename: string;
    status: 'success' | 'error';
    books_added?: number;
    chunks_created?: number;
    processing_time_ms?: number;
    errors?: string[];
    error_message?: string;
}

export default function AdminPanel() {
    const [password, setPassword] = useState(() => {
        if (typeof window !== 'undefined') {
            return localStorage.getItem(ADMIN_PASSWORD_KEY) || '';
        }
        return '';
    });
    const [isUploading, setIsUploading] = useState(false);
    const [uploadResults, setUploadResults] = useState<UploadResult[]>([]);
    const [dragActive, setDragActive] = useState(false);
    const fileInputRef = useRef<HTMLInputElement>(null);

    // Books in database
    const [books, setBooks] = useState<Book[]>([]);
    const [loadingBooks, setLoadingBooks] = useState(false);

    const loadBooks = useCallback(async () => {
        setLoadingBooks(true);
        try {
            const b = await fetchBooks(200);
            setBooks(b);
        } catch {
            // silently fail
        } finally {
            setLoadingBooks(false);
        }
    }, []);

    useEffect(() => {
        loadBooks();
    }, [loadBooks]);

    const savePassword = (pwd: string) => {
        setPassword(pwd);
        if (typeof window !== 'undefined') {
            localStorage.setItem(ADMIN_PASSWORD_KEY, pwd);
        }
    };

    const handleUpload = async (files: FileList | File[]) => {
        if (!password.trim()) {
            setUploadResults([{
                filename: '',
                status: 'error',
                error_message: 'Please enter the admin password first.',
            }]);
            return;
        }

        setIsUploading(true);

        for (const file of Array.from(files)) {
            try {
                const response = await uploadFile(file, password);
                const result = response as any;
                setUploadResults(prev => [{
                    filename: file.name,
                    status: 'success',
                    books_added: result.result?.books_added || 0,
                    chunks_created: result.result?.chunks_created || 0,
                    processing_time_ms: result.result?.processing_time_ms || 0,
                    errors: result.result?.errors || [],
                }, ...prev]);
            } catch (err: any) {
                setUploadResults(prev => [{
                    filename: file.name,
                    status: 'error',
                    error_message: err.message || 'Upload failed',
                }, ...prev]);
            }
        }

        setIsUploading(false);
        // Refresh books list after upload
        loadBooks();
    };

    const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
        if (e.target.files && e.target.files.length > 0) {
            handleUpload(e.target.files);
        }
        e.target.value = '';
    };

    const handleDrop = (e: React.DragEvent) => {
        e.preventDefault();
        setDragActive(false);
        if (e.dataTransfer.files.length > 0) {
            handleUpload(e.dataTransfer.files);
        }
    };

    return (
        <div className="admin-panel">
            <div className="admin-content">
                <div className="admin-header">
                    <div className="admin-icon">⚙️</div>
                    <h1 className="admin-title">Admin — Document Upload</h1>
                    <p className="admin-desc">
                        Upload files to the knowledge base. Files are automatically processed through the pipeline:
                    </p>
                    <div className="pipeline-flow">
                        <span className="pipeline-step">📄 Upload</span>
                        <span className="pipeline-arrow">→</span>
                        <span className="pipeline-step">✂️ Chunk</span>
                        <span className="pipeline-arrow">→</span>
                        <span className="pipeline-step">🧠 Embed</span>
                        <span className="pipeline-arrow">→</span>
                        <span className="pipeline-step">💾 Vector DB</span>
                    </div>
                </div>

                {/* Password Input */}
                <div className="admin-section">
                    <label className="admin-label">Admin Password</label>
                    <input
                        type="password"
                        className="admin-input"
                        placeholder="Enter admin password..."
                        value={password}
                        onChange={(e) => savePassword(e.target.value)}
                    />
                </div>

                {/* Upload Zone */}
                <div
                    className={`upload-zone ${dragActive ? 'drag-active' : ''} ${isUploading ? 'uploading' : ''}`}
                    onDragOver={(e) => { e.preventDefault(); setDragActive(true); }}
                    onDragLeave={() => setDragActive(false)}
                    onDrop={handleDrop}
                    onClick={() => !isUploading && fileInputRef.current?.click()}
                >
                    <input
                        ref={fileInputRef}
                        type="file"
                        accept={ACCEPT_FILE_TYPES}
                        multiple
                        onChange={handleFileSelect}
                        style={{ display: 'none' }}
                    />
                    {isUploading ? (
                        <>
                            <div className="upload-spinner">⏳</div>
                            <div className="upload-text">Processing file...</div>
                            <div className="upload-sub">Extracting → Chunking → Embedding → Indexing</div>
                        </>
                    ) : (
                        <>
                            <div className="upload-icon">📁</div>
                            <div className="upload-text">Drop files here or click to browse</div>
                            <div className="upload-sub">Supported: CSV, PDF, DOCX, TXT, MD</div>
                        </>
                    )}
                </div>

                {/* Upload Results */}
                {uploadResults.length > 0 && (
                    <div className="admin-section">
                        <div className="admin-label">Upload History</div>
                        <div className="upload-results">
                            {uploadResults.map((r, i) => (
                                <div key={i} className={`upload-result ${r.status}`}>
                                    <div className="result-header">
                                        <span className="result-icon">{r.status === 'success' ? '✅' : '❌'}</span>
                                        <span className="result-filename">{r.filename || 'Error'}</span>
                                        {r.processing_time_ms && (
                                            <span className="result-time">{r.processing_time_ms}ms</span>
                                        )}
                                    </div>
                                    {r.status === 'success' ? (
                                        <div className="result-stats">
                                            <span>📚 {r.books_added} books</span>
                                            <span>·</span>
                                            <span>📄 {r.chunks_created} chunks</span>
                                            {r.errors && r.errors.length > 0 && (
                                                <>
                                                    <span>·</span>
                                                    <span>⚠️ {r.errors.length} warnings</span>
                                                </>
                                            )}
                                        </div>
                                    ) : (
                                        <div className="result-error">{r.error_message}</div>
                                    )}
                                </div>
                            ))}
                        </div>
                    </div>
                )}

                {/* Books in Database */}
                <div className="admin-section">
                    <div className="admin-label">
                        Books in Database
                        <span className="book-count-badge">{books.length}</span>
                    </div>
                    <div className="admin-books-toolbar">
                        <button className="admin-refresh-btn" onClick={loadBooks} disabled={loadingBooks}>
                            {loadingBooks ? '⏳' : '🔄'} Refresh
                        </button>
                    </div>
                    <div className="admin-books-list">
                        {books.length === 0 ? (
                            <div className="admin-books-empty">
                                {loadingBooks ? 'Loading...' : 'No books in database yet. Upload a CSV file to add books.'}
                            </div>
                        ) : (
                            books.map((book) => (
                                <div key={book.id} className="admin-book-row">
                                    <div className="admin-book-id">#{book.id}</div>
                                    <div className="admin-book-info">
                                        <div className="admin-book-title">{book.title}</div>
                                        <div className="admin-book-meta">
                                            {book.author} · {book.genre} · {book.published_year || '—'}
                                        </div>
                                    </div>
                                </div>
                            ))
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
}
