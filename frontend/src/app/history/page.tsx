'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import { getHistory, deleteSession, HistoryItem } from '@/lib/api';

export default function HistoryPage() {
    const [sessions, setSessions] = useState<HistoryItem[]>([]);
    const [total, setTotal] = useState(0);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        loadHistory();
    }, []);

    const loadHistory = async () => {
        try {
            setLoading(true);
            const response = await getHistory(50);
            setSessions(response.sessions);
            setTotal(response.total);
            setError(null);
        } catch (err: any) {
            setError(err.response?.data?.detail || 'Failed to load history');
        } finally {
            setLoading(false);
        }
    };

    const handleDelete = async (sessionId: string) => {
        if (!confirm('Are you sure you want to delete this session?')) return;

        try {
            await deleteSession(sessionId);
            setSessions(sessions.filter(s => s.session_id !== sessionId));
            setTotal(total - 1);
        } catch (err) {
            console.error('Delete error:', err);
        }
    };

    const formatDate = (dateStr: string) => {
        return new Date(dateStr).toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit',
        });
    };

    const getStatusBadge = (status: string) => {
        const styles = {
            completed: 'bg-green-100 text-green-800',
            processing: 'bg-blue-100 text-blue-800',
            failed: 'bg-red-100 text-red-800',
        };
        return styles[status as keyof typeof styles] || 'bg-slate-100 text-slate-800';
    };

    return (
        <div className="min-h-screen py-12 px-4 sm:px-6 lg:px-8">
            <div className="max-w-4xl mx-auto">
                {/* Header */}
                <div className="flex items-center justify-between mb-10">
                    <div>
                        <h1 className="text-3xl font-bold text-slate-900 mb-2">Session History</h1>
                        <p className="text-slate-600">
                            {total} diagnostic session{total !== 1 ? 's' : ''} on record
                        </p>
                    </div>
                    <Link
                        href="/diagnose"
                        className="px-6 py-3 bg-blue-600 text-white rounded-xl hover:bg-blue-700 transition-colors flex items-center gap-2"
                    >
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                        </svg>
                        New Diagnosis
                    </Link>
                </div>

                {/* Loading State */}
                {loading && (
                    <div className="text-center py-20">
                        <div className="w-12 h-12 border-4 border-blue-200 border-t-blue-600 rounded-full animate-spin mx-auto mb-4" />
                        <p className="text-slate-500">Loading history...</p>
                    </div>
                )}

                {/* Error State */}
                {error && !loading && (
                    <div className="bg-red-50 border border-red-200 rounded-xl p-8 text-center">
                        <p className="text-red-700 mb-4">{error}</p>
                        <button
                            onClick={loadHistory}
                            className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700"
                        >
                            Retry
                        </button>
                    </div>
                )}

                {/* Empty State */}
                {!loading && !error && sessions.length === 0 && (
                    <div className="bg-white rounded-2xl shadow-lg p-12 text-center">
                        <div className="w-20 h-20 bg-slate-100 rounded-full flex items-center justify-center mx-auto mb-6">
                            <svg className="w-10 h-10 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                            </svg>
                        </div>
                        <h2 className="text-xl font-semibold text-slate-900 mb-2">No Sessions Yet</h2>
                        <p className="text-slate-600 mb-6">
                            Start your first diagnostic analysis to see it appear here.
                        </p>
                        <Link
                            href="/diagnose"
                            className="inline-flex items-center px-6 py-3 bg-blue-600 text-white rounded-xl hover:bg-blue-700 transition-colors"
                        >
                            Start First Diagnosis
                        </Link>
                    </div>
                )}

                {/* Session List */}
                {!loading && !error && sessions.length > 0 && (
                    <div className="space-y-4">
                        {sessions.map((session) => (
                            <div
                                key={session.session_id}
                                className="bg-white rounded-xl shadow-md border border-slate-200 p-6 hover:shadow-lg transition-shadow"
                            >
                                <div className="flex items-center justify-between">
                                    <div className="flex-1">
                                        <div className="flex items-center gap-3 mb-2">
                                            <span className={`px-3 py-1 rounded-full text-xs font-medium ${getStatusBadge(session.status)}`}>
                                                {session.status}
                                            </span>
                                            <span className="text-sm text-slate-500">
                                                {formatDate(session.created_at)}
                                            </span>
                                        </div>

                                        {session.top_diagnosis ? (
                                            <div>
                                                <h3 className="font-semibold text-slate-900">{session.top_diagnosis}</h3>
                                                {session.confidence && (
                                                    <div className="flex items-center gap-2 mt-1">
                                                        <div className="w-24 h-2 bg-slate-200 rounded-full overflow-hidden">
                                                            <div
                                                                className="h-full bg-blue-500"
                                                                style={{ width: `${session.confidence}%` }}
                                                            />
                                                        </div>
                                                        <span className="text-sm text-slate-600">{session.confidence.toFixed(0)}%</span>
                                                    </div>
                                                )}
                                            </div>
                                        ) : (
                                            <p className="text-slate-500 text-sm">
                                                {session.status === 'processing' ? 'Analysis in progress...' : 'No diagnosis available'}
                                            </p>
                                        )}
                                    </div>

                                    <div className="flex items-center gap-2">
                                        {session.status === 'completed' && (
                                            <Link
                                                href={`/diagnose?session=${session.session_id}`}
                                                className="px-4 py-2 text-blue-600 hover:bg-blue-50 rounded-lg transition-colors text-sm font-medium"
                                            >
                                                View Details
                                            </Link>
                                        )}
                                        <button
                                            onClick={() => handleDelete(session.session_id)}
                                            className="p-2 text-slate-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                                        >
                                            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                                            </svg>
                                        </button>
                                    </div>
                                </div>
                            </div>
                        ))}
                    </div>
                )}
            </div>
        </div>
    );
}
