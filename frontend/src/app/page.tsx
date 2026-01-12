'use client';

import { useState } from 'react';
import Link from 'next/link';

export default function HomePage() {
    return (
        <div className="animate-fade-in">
            {/* Hero Section */}
            <section className="relative overflow-hidden py-20 lg:py-32">
                <div className="absolute inset-0 bg-gradient-to-br from-blue-50 via-white to-teal-50" />
                <div className="absolute inset-0 bg-[url('data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNjAiIGhlaWdodD0iNjAiIHZpZXdCb3g9IjAgMCA2MCA2MCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48ZyBmaWxsPSJub25lIiBmaWxsLXJ1bGU9ImV2ZW5vZGQiPjxnIGZpbGw9IiM5M2M1ZmQiIGZpbGwtb3BhY2l0eT0iMC4xIj48Y2lyY2xlIGN4PSIzMCIgY3k9IjMwIiByPSIxLjUiLz48L2c+PC9nPjwvc3ZnPg==')] opacity-50" />

                <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
                    <div className="inline-flex items-center px-4 py-2 rounded-full bg-blue-100 text-blue-700 text-sm font-medium mb-8">
                        <span className="w-2 h-2 bg-green-500 rounded-full mr-2 animate-pulse" />
                        AI-Powered Clinical Decision Support
                    </div>

                    <h1 className="text-4xl md:text-5xl lg:text-6xl font-bold text-slate-900 mb-6">
                        Multi-Agent{' '}
                        <span className="gradient-text">Medical Diagnostics</span>
                    </h1>

                    <p className="text-lg md:text-xl text-slate-600 max-w-3xl mx-auto mb-10">
                        Advanced AI system that analyzes medical reports using 5 specialist agents,
                        similar to how multiple doctors collaborate to provide comprehensive diagnostic insights.
                    </p>

                    <div className="flex flex-col sm:flex-row gap-4 justify-center">
                        <Link
                            href="/diagnose"
                            className="inline-flex items-center justify-center px-8 py-4 text-lg font-semibold text-white bg-gradient-to-r from-blue-600 to-blue-700 rounded-xl hover:from-blue-700 hover:to-blue-800 transform hover:scale-105 transition-all shadow-lg shadow-blue-500/25"
                        >
                            Start Diagnosis
                            <svg className="ml-2 w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7l5 5m0 0l-5 5m5-5H6" />
                            </svg>
                        </Link>
                        <Link
                            href="/history"
                            className="inline-flex items-center justify-center px-8 py-4 text-lg font-semibold text-slate-700 bg-white rounded-xl border-2 border-slate-200 hover:border-blue-300 hover:text-blue-600 transition-all"
                        >
                            View History
                        </Link>
                    </div>
                </div>
            </section>

            {/* Features Section */}
            <section className="py-20 bg-white">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                    <div className="text-center mb-16">
                        <h2 className="text-3xl md:text-4xl font-bold text-slate-900 mb-4">
                            How It Works
                        </h2>
                        <p className="text-lg text-slate-600 max-w-2xl mx-auto">
                            Our system uses multiple AI specialists working in parallel to analyze your medical report
                            and provide accurate diagnostic insights.
                        </p>
                    </div>

                    <div className="grid md:grid-cols-3 gap-8">
                        {/* Step 1 */}
                        <div className="group p-8 rounded-2xl bg-gradient-to-br from-blue-50 to-white border border-blue-100 card-hover">
                            <div className="w-14 h-14 bg-blue-600 rounded-xl flex items-center justify-center text-white text-xl font-bold mb-6 group-hover:scale-110 transition-transform">
                                1
                            </div>
                            <h3 className="text-xl font-semibold text-slate-900 mb-3">Submit Report</h3>
                            <p className="text-slate-600">
                                Enter your medical report, symptoms, or clinical notes. Our system accepts
                                free-text input for maximum flexibility.
                            </p>
                        </div>

                        {/* Step 2 */}
                        <div className="group p-8 rounded-2xl bg-gradient-to-br from-teal-50 to-white border border-teal-100 card-hover">
                            <div className="w-14 h-14 bg-teal-600 rounded-xl flex items-center justify-center text-white text-xl font-bold mb-6 group-hover:scale-110 transition-transform">
                                2
                            </div>
                            <h3 className="text-xl font-semibold text-slate-900 mb-3">AI Analysis</h3>
                            <p className="text-slate-600">
                                5 specialist AI agents (Cardiology, Neurology, Gastro, General, Emergency)
                                analyze your report in parallel.
                            </p>
                        </div>

                        {/* Step 3 */}
                        <div className="group p-8 rounded-2xl bg-gradient-to-br from-purple-50 to-white border border-purple-100 card-hover">
                            <div className="w-14 h-14 bg-purple-600 rounded-xl flex items-center justify-center text-white text-xl font-bold mb-6 group-hover:scale-110 transition-transform">
                                3
                            </div>
                            <h3 className="text-xl font-semibold text-slate-900 mb-3">Get Results</h3>
                            <p className="text-slate-600">
                                Receive top 3 diagnoses with confidence scores, reasoning,
                                and recommendations. Download PDF reports.
                            </p>
                        </div>
                    </div>
                </div>
            </section>

            {/* Specialist Agents Section */}
            <section className="py-20 bg-slate-50">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                    <div className="text-center mb-16">
                        <h2 className="text-3xl md:text-4xl font-bold text-slate-900 mb-4">
                            Our Specialist AI Agents
                        </h2>
                        <p className="text-lg text-slate-600 max-w-2xl mx-auto">
                            Each agent brings domain-specific expertise to ensure accurate and comprehensive analysis.
                        </p>
                    </div>

                    <div className="grid sm:grid-cols-2 lg:grid-cols-5 gap-6">
                        {[
                            { name: 'Cardiology', icon: '❤️', color: 'red', desc: 'Heart & cardiovascular' },
                            { name: 'Neurology', icon: '🧠', color: 'purple', desc: 'Brain & nervous system' },
                            { name: 'Gastro', icon: '🫁', color: 'orange', desc: 'Digestive system' },
                            { name: 'General', icon: '🩺', color: 'blue', desc: 'Internal medicine' },
                            { name: 'Emergency', icon: '🚨', color: 'red', desc: 'Critical conditions' },
                        ].map((agent) => (
                            <div
                                key={agent.name}
                                className="bg-white p-6 rounded-xl text-center border border-slate-200 hover:shadow-lg transition-shadow"
                            >
                                <div className="text-4xl mb-3">{agent.icon}</div>
                                <h3 className="font-semibold text-slate-900">{agent.name}</h3>
                                <p className="text-sm text-slate-500 mt-1">{agent.desc}</p>
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            {/* Disclaimer Section */}
            <section className="py-16 bg-amber-50 border-y border-amber-200">
                <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
                    <div className="inline-flex items-center justify-center w-16 h-16 bg-amber-100 rounded-full mb-6">
                        <svg className="w-8 h-8 text-amber-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                        </svg>
                    </div>
                    <h2 className="text-2xl font-bold text-amber-900 mb-4">Important Medical Disclaimer</h2>
                    <p className="text-amber-800 leading-relaxed">
                        This system is a <strong>Clinical Decision Support System (CDSS)</strong> designed to assist,
                        not replace, healthcare professionals. The AI-generated insights are for informational purposes only
                        and should not be used as a substitute for professional medical advice, diagnosis, or treatment.
                        Always consult with a qualified healthcare provider for medical concerns.
                    </p>
                </div>
            </section>
        </div>
    );
}
