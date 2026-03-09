'use client';

import { useState, useEffect, useCallback } from 'react';
import { fetchBooks } from '@/lib/api';
import type { BookDisplay } from '@/lib/types';

const SPINE_COLORS = ['#8B4513', '#556B2F', '#8B0000', '#706040', '#4B0082', '#2E4A3E', '#705030', '#5D3A1A', '#3E2723', '#4E6B4D'];
const EMOJIS = ['📕', '📗', '📘', '📙', '📔', '📓', '📒', '📖', '📚', '🔖'];

interface SidebarRightProps {
    onAskAbout: (bookTitle: string) => void;
}

export default function SidebarRight({ onAskAbout }: SidebarRightProps) {
    const [books, setBooks] = useState<{ id: number; title: string; author: string; genre: string; year: string; emoji: string; spineColor: string }[]>([]);
    const [search, setSearch] = useState('');
    const [loading, setLoading] = useState(false);

    const loadBooks = useCallback(async () => {
        setLoading(true);
        try {
            const rawBooks = await fetchBooks(200);
            setBooks(rawBooks.map((b: any, i: number) => ({
                id: b.id,
                title: b.title || 'Unknown',
                author: b.author || 'Unknown',
                genre: b.genre || 'General',
                year: b.published_year?.toString() || '—',
                emoji: EMOJIS[i % EMOJIS.length],
                spineColor: SPINE_COLORS[i % SPINE_COLORS.length],
            })));
        } catch {
            setBooks([]);
        } finally {
            setLoading(false);
        }
    }, []);

    useEffect(() => {
        loadBooks();
    }, [loadBooks]);

    const filtered = search.trim()
        ? books.filter(b =>
            b.title.toLowerCase().includes(search.toLowerCase()) ||
            b.author.toLowerCase().includes(search.toLowerCase()) ||
            b.genre.toLowerCase().includes(search.toLowerCase())
        )
        : books;

    return (
        <aside className="sidebar-right">
            <div className="right-scroll">
                {/* Books Header */}
                <div className="sidebar-section">
                    <div className="sidebar-label">
                        Library
                        <span className="book-count-badge">{books.length}</span>
                    </div>
                    <div className="search-box">
                        <span className="search-icon">🔍</span>
                        <input
                            className="search-input"
                            placeholder="Search books..."
                            value={search}
                            onChange={(e) => setSearch(e.target.value)}
                        />
                    </div>
                </div>

                {/* Books List */}
                <div className="book-list-right">
                    {loading ? (
                        <div className="books-loading">Loading books...</div>
                    ) : filtered.length === 0 ? (
                        <div className="books-loading">
                            {search ? 'No books match your search' : 'No books yet — upload via Admin'}
                        </div>
                    ) : (
                        filtered.map((book) => (
                            <div
                                key={book.id}
                                className="book-item-right"
                                onClick={() => onAskAbout(book.title)}
                                title={`Click to ask about "${book.title}"`}
                            >
                                <div className="book-spine-right" style={{ background: book.spineColor }} />
                                <div className="book-info-right">
                                    <div className="book-title-right">{book.emoji} {book.title}</div>
                                    <div className="book-author-right">{book.author}</div>
                                    <div className="book-meta-right">
                                        <span>{book.genre}</span>
                                        <span>·</span>
                                        <span>{book.year}</span>
                                    </div>
                                </div>
                            </div>
                        ))
                    )}
                </div>
            </div>

            {/* Bottom bar */}
            <div className="guardrail-bar">
                <span className="guardrail-icon">🛡️</span>
                <span className="guardrail-text">4-layer guardrails active · content verified</span>
            </div>
        </aside>
    );
}
