import type { Metadata } from 'next';
import '@/styles/globals.css';

export const metadata: Metadata = {
    title: 'AI Medical Diagnostics - Clinical Decision Support System',
    description: 'Multi-agent AI-powered medical diagnostic assistant using specialist AI agents to analyze medical reports and provide diagnostic insights.',
    keywords: ['medical diagnostics', 'AI healthcare', 'clinical decision support', 'CDSS'],
};

export default function RootLayout({
    children,
}: {
    children: React.ReactNode;
}) {
    return (
        <html lang="en">
            <head>
                <link rel="preconnect" href="https://fonts.googleapis.com" />
                <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
                <link
                    href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap"
                    rel="stylesheet"
                />
            </head>
            <body className="font-sans antialiased">
                <div className="min-h-screen flex flex-col">
                    {/* Header */}
                    <header className="glass sticky top-0 z-50 border-b border-slate-200/50">
                        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                            <div className="flex items-center justify-between h-16">
                                <a href="/" className="flex items-center space-x-3">
                                    <div className="w-10 h-10 bg-gradient-to-br from-blue-600 to-teal-500 rounded-xl flex items-center justify-center">
                                        <svg
                                            className="w-6 h-6 text-white"
                                            fill="none"
                                            stroke="currentColor"
                                            viewBox="0 0 24 24"
                                        >
                                            <path
                                                strokeLinecap="round"
                                                strokeLinejoin="round"
                                                strokeWidth={2}
                                                d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"
                                            />
                                        </svg>
                                    </div>
                                    <div>
                                        <h1 className="text-lg font-bold gradient-text">AI Medical Diagnostics</h1>
                                        <p className="text-xs text-slate-500">Clinical Decision Support System</p>
                                    </div>
                                </a>

                                <nav className="hidden md:flex items-center space-x-6">
                                    <a
                                        href="/diagnose"
                                        className="text-sm font-medium text-slate-600 hover:text-blue-600 transition-colors"
                                    >
                                        New Diagnosis
                                    </a>
                                    <a
                                        href="/history"
                                        className="text-sm font-medium text-slate-600 hover:text-blue-600 transition-colors"
                                    >
                                        History
                                    </a>
                                </nav>
                            </div>
                        </div>
                    </header>

                    {/* Main content */}
                    <main className="flex-1">{children}</main>

                    {/* Footer */}
                    <footer className="bg-slate-900 text-white py-8">
                        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                            <div className="text-center">
                                <p className="text-sm text-slate-400">
                                    ⚠️ This is a Clinical Decision Support System (CDSS). It does NOT replace
                                    professional medical advice.
                                </p>
                                <p className="text-xs text-slate-500 mt-2">
                                    © 2024 AI Medical Diagnostics. For informational purposes only.
                                </p>
                            </div>
                        </div>
                    </footer>
                </div>
            </body>
        </html>
    );
}
