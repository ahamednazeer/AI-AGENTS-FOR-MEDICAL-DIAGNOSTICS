'use client';

import { useState, useEffect, useCallback, Suspense } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import { submitDiagnosis, getDiagnosisResult, downloadReport, DiagnosisResult, SessionResponse } from '@/lib/api';

type ProcessingStatus = 'idle' | 'submitting' | 'processing' | 'completed' | 'failed';

const EXAMPLE_REPORT = `Patient is a 55-year-old male presenting with:
- Chest pain radiating to left arm and jaw, started 2 hours ago
- Shortness of breath and diaphoresis
- History of hypertension and type 2 diabetes
- Current BP: 150/95 mmHg, HR: 98 bpm
- ECG shows ST-segment elevation in leads V1-V4
- Troponin I: 0.45 ng/mL (elevated)`;

function DiagnoseContent() {
    const router = useRouter();
    const searchParams = useSearchParams();
    const [medicalReport, setMedicalReport] = useState('');
    const [patientAge, setPatientAge] = useState<number | undefined>();
    const [patientGender, setPatientGender] = useState<'male' | 'female' | 'other' | undefined>();
    const [saveHistory, setSaveHistory] = useState(true);
    const [disclaimerAccepted, setDisclaimerAccepted] = useState(false);

    const [status, setStatus] = useState<ProcessingStatus>('idle');
    const [sessionId, setSessionId] = useState<string | null>(null);
    const [result, setResult] = useState<SessionResponse | null>(null);
    const [errorMessage, setErrorMessage] = useState<string | null>(null);
    const [pollingCount, setPollingCount] = useState(0);

    // Validation
    const charCount = medicalReport.length;
    const isValidLength = charCount >= 50 && charCount <= 10000;
    const canSubmit = isValidLength && disclaimerAccepted && status === 'idle';

    // Load session from URL query parameter (for history view details)
    useEffect(() => {
        const sessionParam = searchParams.get('session');
        if (sessionParam) {
            setSessionId(sessionParam);
            setStatus('processing');
            loadSessionDetails(sessionParam);
        }
    }, [searchParams]);

    // Load session details for history view
    const loadSessionDetails = async (sid: string) => {
        try {
            const response = await getDiagnosisResult(sid);
            setResult(response);
            if (response.status === 'completed') {
                setStatus('completed');
            } else if (response.status === 'failed') {
                setErrorMessage(response.error_message || 'Session failed');
                setStatus('failed');
            } else {
                setStatus('processing');
                setTimeout(() => pollForResults(sid), 2000);
            }
        } catch (error) {
            console.error('Load session error:', error);
            setErrorMessage('Failed to load session');
            setStatus('failed');
        }
    };

    // Poll for results
    const pollForResults = useCallback(async (sid: string) => {
        try {
            const response = await getDiagnosisResult(sid);

            if (response.status === 'completed') {
                setResult(response);
                setStatus('completed');
            } else if (response.status === 'failed') {
                setErrorMessage(response.error_message || 'Processing failed');
                setStatus('failed');
            } else {
                // Still processing, poll again
                setPollingCount(prev => prev + 1);
                setTimeout(() => pollForResults(sid), 2000);
            }
        } catch (error) {
            console.error('Polling error:', error);
            setErrorMessage('Failed to check status');
            setStatus('failed');
        }
    }, []);

    // Handle form submission
    const handleSubmit = async () => {
        if (!canSubmit) return;

        setStatus('submitting');
        setErrorMessage(null);
        setResult(null);

        try {
            const response = await submitDiagnosis({
                medical_report: medicalReport,
                save_history: saveHistory,
                patient_age: patientAge,
                patient_gender: patientGender,
            });

            setSessionId(response.session_id);
            setStatus('processing');
            setPollingCount(0);

            // Start polling
            setTimeout(() => pollForResults(response.session_id), 2000);
        } catch (error: any) {
            console.error('Submission error:', error);
            setErrorMessage(error.response?.data?.detail || 'Failed to submit report');
            setStatus('failed');
        }
    };

    // Handle PDF download
    const handleDownloadPdf = async () => {
        if (!sessionId) return;

        try {
            const blob = await downloadReport(sessionId);
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `diagnostic_report_${sessionId.substring(0, 8)}.pdf`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
        } catch (error) {
            console.error('Download error:', error);
        }
    };

    // Reset form
    const handleReset = () => {
        setMedicalReport('');
        setPatientAge(undefined);
        setPatientGender(undefined);
        setStatus('idle');
        setSessionId(null);
        setResult(null);
        setErrorMessage(null);
        setPollingCount(0);
        setDisclaimerAccepted(false);
    };

    return (
        <div className="min-h-screen py-12 px-4 sm:px-6 lg:px-8">
            <div className="max-w-4xl mx-auto">
                {/* Header */}
                <div className="text-center mb-10">
                    <h1 className="text-3xl font-bold text-slate-900 mb-2">AI Diagnostic Analysis</h1>
                    <p className="text-slate-600">
                        Submit a medical report for analysis by our specialist AI agents
                    </p>
                </div>

                {status === 'idle' && (
                    <div className="animate-fade-in">
                        {/* Input Form */}
                        <div className="bg-white rounded-2xl shadow-xl p-8 border border-slate-200">
                            {/* Disclaimer */}
                            <div className="mb-8 p-4 bg-amber-50 border border-amber-200 rounded-xl">
                                <label className="flex items-start gap-3 cursor-pointer">
                                    <input
                                        type="checkbox"
                                        checked={disclaimerAccepted}
                                        onChange={(e) => setDisclaimerAccepted(e.target.checked)}
                                        className="mt-1 w-5 h-5 text-blue-600 rounded focus:ring-blue-500"
                                    />
                                    <span className="text-sm text-amber-800">
                                        I understand this is a <strong>Clinical Decision Support System (CDSS)</strong> and not a replacement
                                        for professional medical advice. The results should be reviewed by a qualified healthcare provider.
                                    </span>
                                </label>
                            </div>

                            {/* Medical Report Input */}
                            <div className="mb-6">
                                <div className="flex justify-between items-center mb-2">
                                    <label className="text-sm font-medium text-slate-700">Medical Report</label>
                                    <button
                                        onClick={() => setMedicalReport(EXAMPLE_REPORT)}
                                        className="text-xs text-blue-600 hover:text-blue-700"
                                    >
                                        Load Example
                                    </button>
                                </div>
                                <textarea
                                    value={medicalReport}
                                    onChange={(e) => setMedicalReport(e.target.value)}
                                    placeholder="Enter the medical report, symptoms, clinical notes, or lab results here..."
                                    className="w-full h-64 p-4 border border-slate-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 resize-none text-slate-800"
                                />
                                <div className="flex justify-between mt-2 text-xs">
                                    <span className={charCount < 50 ? 'text-red-500' : 'text-slate-500'}>
                                        {charCount < 50 ? `${50 - charCount} more characters needed` : 'Minimum length met'}
                                    </span>
                                    <span className={charCount > 10000 ? 'text-red-500' : 'text-slate-500'}>
                                        {charCount.toLocaleString()} / 10,000 characters
                                    </span>
                                </div>
                            </div>

                            {/* Optional Fields */}
                            <div className="grid grid-cols-2 gap-4 mb-6">
                                <div>
                                    <label className="block text-sm font-medium text-slate-700 mb-2">
                                        Patient Age (optional)
                                    </label>
                                    <input
                                        type="number"
                                        value={patientAge || ''}
                                        onChange={(e) => setPatientAge(e.target.value ? parseInt(e.target.value) : undefined)}
                                        placeholder="e.g., 55"
                                        min={0}
                                        max={150}
                                        className="w-full p-3 border border-slate-300 rounded-xl focus:ring-2 focus:ring-blue-500"
                                    />
                                </div>
                                <div>
                                    <label className="block text-sm font-medium text-slate-700 mb-2">
                                        Patient Gender (optional)
                                    </label>
                                    <select
                                        value={patientGender || ''}
                                        onChange={(e) => setPatientGender(e.target.value as any || undefined)}
                                        className="w-full p-3 border border-slate-300 rounded-xl focus:ring-2 focus:ring-blue-500"
                                    >
                                        <option value="">Select...</option>
                                        <option value="male">Male</option>
                                        <option value="female">Female</option>
                                        <option value="other">Other</option>
                                    </select>
                                </div>
                            </div>

                            {/* Save History Toggle */}
                            <div className="mb-8">
                                <label className="flex items-center gap-3 cursor-pointer">
                                    <input
                                        type="checkbox"
                                        checked={saveHistory}
                                        onChange={(e) => setSaveHistory(e.target.checked)}
                                        className="w-5 h-5 text-blue-600 rounded focus:ring-blue-500"
                                    />
                                    <span className="text-sm text-slate-600">Save this session in history</span>
                                </label>
                            </div>

                            {/* Submit Button */}
                            <button
                                onClick={handleSubmit}
                                disabled={!canSubmit}
                                className={`w-full py-4 text-lg font-semibold rounded-xl transition-all ${canSubmit
                                    ? 'bg-gradient-to-r from-blue-600 to-blue-700 text-white hover:from-blue-700 hover:to-blue-800 shadow-lg'
                                    : 'bg-slate-200 text-slate-400 cursor-not-allowed'
                                    }`}
                            >
                                Analyze with AI Specialists
                            </button>
                        </div>
                    </div>
                )}

                {/* Processing Status */}
                {(status === 'submitting' || status === 'processing') && (
                    <div className="animate-fade-in">
                        <div className="bg-white rounded-2xl shadow-xl p-12 border border-slate-200 text-center">
                            <div className="relative mx-auto w-24 h-24 mb-8">
                                <div className="absolute inset-0 border-4 border-blue-200 rounded-full"></div>
                                <div className="absolute inset-0 border-4 border-blue-600 border-t-transparent rounded-full animate-spin"></div>
                                <div className="absolute inset-4 bg-blue-100 rounded-full flex items-center justify-center">
                                    <span className="text-2xl">🔬</span>
                                </div>
                            </div>

                            <h2 className="text-2xl font-bold text-slate-900 mb-4">
                                {status === 'submitting' ? 'Submitting Report...' : 'Analyzing with AI Specialists'}
                            </h2>

                            <p className="text-slate-600 mb-8">
                                Our 5 specialist agents are analyzing your medical report in parallel.
                                This typically takes 15-30 seconds.
                            </p>

                            {/* Agent Status */}
                            <div className="grid grid-cols-5 gap-4 max-w-lg mx-auto">
                                {['Cardiology', 'Neurology', 'Gastro', 'General', 'Emergency'].map((agent, i) => (
                                    <div key={agent} className="text-center">
                                        <div className={`w-10 h-10 mx-auto rounded-full bg-blue-100 flex items-center justify-center mb-2 ${pollingCount > i ? 'bg-green-100' : 'agent-processing'}`}>
                                            {pollingCount > i ? '✓' : '⏳'}
                                        </div>
                                        <span className="text-xs text-slate-500">{agent}</span>
                                    </div>
                                ))}
                            </div>
                        </div>
                    </div>
                )}

                {/* Error State */}
                {status === 'failed' && (
                    <div className="animate-fade-in">
                        <div className="bg-white rounded-2xl shadow-xl p-12 border border-red-200 text-center">
                            <div className="w-20 h-20 mx-auto mb-6 bg-red-100 rounded-full flex items-center justify-center">
                                <span className="text-4xl">❌</span>
                            </div>
                            <h2 className="text-2xl font-bold text-red-900 mb-4">Analysis Failed</h2>
                            <p className="text-red-700 mb-8">{errorMessage || 'An unexpected error occurred'}</p>
                            <button
                                onClick={handleReset}
                                className="px-8 py-3 bg-red-600 text-white rounded-xl hover:bg-red-700 transition-colors"
                            >
                                Try Again
                            </button>
                        </div>
                    </div>
                )}

                {/* Results */}
                {status === 'completed' && result && (
                    <div className="animate-fade-in space-y-6">
                        {/* Summary Card */}
                        <div className="bg-gradient-to-r from-blue-600 to-teal-600 rounded-2xl shadow-xl p-8 text-white">
                            <div className="flex items-center justify-between mb-4">
                                <h2 className="text-2xl font-bold">Diagnostic Results</h2>
                                <span className="px-3 py-1 bg-white/20 rounded-full text-sm">
                                    Completed in {((result.processing_time_ms || 0) / 1000).toFixed(1)}s
                                </span>
                            </div>
                            {result.summary && <p className="text-blue-100 text-lg">{result.summary}</p>}
                        </div>

                        {/* Warnings */}
                        {result.warnings && result.warnings.length > 0 && (
                            <div className="bg-amber-50 border border-amber-200 rounded-xl p-6">
                                <h3 className="font-semibold text-amber-900 mb-3 flex items-center gap-2">
                                    <span>⚠️</span> Important Notices
                                </h3>
                                <ul className="space-y-2">
                                    {result.warnings.map((warning, i) => (
                                        <li key={i} className="text-amber-800 text-sm">{warning}</li>
                                    ))}
                                </ul>
                            </div>
                        )}

                        {/* Top Diagnoses */}
                        <div className="space-y-4">
                            {result.diagnoses.map((diagnosis) => (
                                <DiagnosisCard key={diagnosis.rank} diagnosis={diagnosis} />
                            ))}
                        </div>

                        {/* Actions */}
                        <div className="flex gap-4 justify-center pt-6">
                            <button
                                onClick={handleDownloadPdf}
                                className="px-6 py-3 bg-blue-600 text-white rounded-xl hover:bg-blue-700 transition-colors flex items-center gap-2"
                            >
                                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                                </svg>
                                Download PDF Report
                            </button>
                            <button
                                onClick={handleReset}
                                className="px-6 py-3 bg-slate-200 text-slate-700 rounded-xl hover:bg-slate-300 transition-colors"
                            >
                                New Analysis
                            </button>
                        </div>

                        {/* Disclaimer */}
                        <div className="text-center text-sm text-slate-500 pt-4">
                            {result.disclaimer}
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}

// Diagnosis Card Component - Viva-Ready Improvements
function DiagnosisCard({ diagnosis }: { diagnosis: DiagnosisResult }) {
    const [expanded, setExpanded] = useState(false);
    const [showConfidenceTooltip, setShowConfidenceTooltip] = useState(false);

    const severityStyles = {
        low: 'bg-green-100 text-green-800 border-green-200',
        moderate: 'bg-yellow-100 text-yellow-800 border-yellow-200',
        high: 'bg-orange-100 text-orange-800 border-orange-200',
        critical: 'bg-red-100 text-red-800 border-red-200',
    };

    const agentBadges: Record<string, { abbrev: string; color: string }> = {
        cardiology: { abbrev: 'CARD', color: 'bg-red-100 text-red-700' },
        neurology: { abbrev: 'NEURO', color: 'bg-purple-100 text-purple-700' },
        gastroenterology: { abbrev: 'GI', color: 'bg-amber-100 text-amber-700' },
        general_medicine: { abbrev: 'GEN', color: 'bg-blue-100 text-blue-700' },
        emergency: { abbrev: 'ER', color: 'bg-rose-100 text-rose-700' },
    };

    return (
        <div className="bg-white rounded-2xl shadow-lg border border-slate-200 overflow-hidden">
            {/* Header */}
            <div
                className="p-6 cursor-pointer hover:bg-slate-50 transition-colors"
                onClick={() => setExpanded(!expanded)}
            >
                <div className="flex items-start justify-between">
                    <div className="flex items-center gap-4">
                        <div className="w-12 h-12 bg-blue-100 rounded-xl flex items-center justify-center text-blue-700 font-bold text-lg">
                            #{diagnosis.rank}
                        </div>
                        <div>
                            <h3 className="text-lg font-semibold text-slate-900">{diagnosis.diagnosis_name}</h3>
                            <div className="flex items-center gap-2 mt-1">
                                {diagnosis.icd10_code && (
                                    <span className="text-xs bg-slate-100 text-slate-600 px-2 py-1 rounded">
                                        ICD-10: {diagnosis.icd10_code}
                                    </span>
                                )}
                                <span className={`text-xs px-2 py-1 rounded border ${severityStyles[diagnosis.severity]}`}>
                                    {diagnosis.severity.toUpperCase()}
                                </span>
                            </div>
                        </div>
                    </div>

                    <div className="text-right relative">
                        <div
                            className="text-2xl font-bold text-blue-600 cursor-help"
                            onMouseEnter={() => setShowConfidenceTooltip(true)}
                            onMouseLeave={() => setShowConfidenceTooltip(false)}
                        >
                            {diagnosis.confidence_score.toFixed(0)}%
                            <span className="text-xs ml-1">ⓘ</span>
                        </div>

                        {/* Confidence Tooltip */}
                        {showConfidenceTooltip && (
                            <div className="absolute right-0 top-8 w-64 p-3 bg-slate-800 text-white text-xs rounded-lg shadow-xl z-10">
                                Confidence is derived from agent agreement, symptom relevance, and reasoning strength — not a statistical probability.
                            </div>
                        )}

                        {/* Agent Pills */}
                        <div className="flex gap-1 mt-1 justify-end">
                            {diagnosis.contributing_agents.map((agent) => {
                                const badge = agentBadges[agent] || { abbrev: 'MD', color: 'bg-slate-100 text-slate-700' };
                                return (
                                    <span
                                        key={agent}
                                        className={`text-[10px] font-semibold px-1.5 py-0.5 rounded ${badge.color}`}
                                        title={agent.replace('_', ' ')}
                                    >
                                        {badge.abbrev}
                                    </span>
                                );
                            })}
                        </div>
                        <div className="text-xs text-slate-500">{diagnosis.agent_consensus}/5 specialists</div>
                    </div>
                </div>

                {/* Confidence Bar */}
                <div className="mt-4 h-2 bg-slate-200 rounded-full overflow-hidden">
                    <div
                        className="h-full bg-gradient-to-r from-blue-500 to-teal-500 transition-all duration-500"
                        style={{ width: `${diagnosis.confidence_score}%` }}
                    />
                </div>
            </div>

            {/* Expanded Content */}
            {expanded && (
                <div className="px-6 pb-6 border-t border-slate-100 animate-fade-in">
                    <div className="pt-4 space-y-4">

                        {/* Recommended Action - Viva Feature */}
                        {diagnosis.recommended_action && (
                            <div className="bg-blue-50 border border-blue-200 p-4 rounded-lg">
                                <h4 className="text-sm font-semibold text-blue-800 mb-1">Recommended Action</h4>
                                <p className="text-sm text-blue-700">{diagnosis.recommended_action}</p>
                            </div>
                        )}

                        {/* Why Less Likely - Viva Feature (for rank > 1) */}
                        {diagnosis.rank > 1 && diagnosis.why_less_likely && (
                            <div className="bg-amber-50 border border-amber-200 p-4 rounded-lg">
                                <h4 className="text-sm font-semibold text-amber-800 mb-1">
                                    Why {diagnosis.diagnosis_name} is Less Likely
                                </h4>
                                <p className="text-sm text-amber-700">{diagnosis.why_less_likely}</p>
                            </div>
                        )}

                        {/* Contributing Specialists - Enhanced */}
                        <div>
                            <h4 className="text-sm font-medium text-slate-500 mb-2">Supporting Specialists</h4>
                            <div className="flex gap-2 flex-wrap">
                                {diagnosis.contributing_agents.map((agent) => {
                                    const badge = agentBadges[agent] || { abbrev: 'MD', color: 'bg-slate-100 text-slate-700' };
                                    return (
                                        <span key={agent} className={`px-3 py-1.5 rounded-full text-sm flex items-center gap-1.5 ${badge.color}`}>
                                            <span className="font-semibold">{badge.abbrev}</span>
                                            <span className="capitalize">{agent.replace('_', ' ')}</span>
                                        </span>
                                    );
                                })}
                            </div>
                        </div>

                        {/* Reasoning */}
                        {diagnosis.reasoning && (
                            <div>
                                <h4 className="text-sm font-medium text-slate-500 mb-2">Clinical Reasoning</h4>
                                <p className="text-slate-700 text-sm leading-relaxed whitespace-pre-line">{diagnosis.reasoning}</p>
                            </div>
                        )}

                        {/* Evidence */}
                        {diagnosis.evidence && (
                            <div>
                                <h4 className="text-sm font-medium text-slate-500 mb-2">Supporting Evidence</h4>
                                <p className="text-slate-700 text-sm">{diagnosis.evidence}</p>
                            </div>
                        )}

                        {/* Recommended Tests */}
                        {diagnosis.recommended_tests.length > 0 && (
                            <div>
                                <h4 className="text-sm font-medium text-slate-500 mb-2">Recommended Tests</h4>
                                <ul className="list-disc list-inside text-sm text-slate-700 space-y-1">
                                    {diagnosis.recommended_tests.map((test, i) => (
                                        <li key={i}>{test}</li>
                                    ))}
                                </ul>
                            </div>
                        )}

                        {/* Red Flags with Action */}
                        {diagnosis.red_flags.length > 0 && (
                            <div className="bg-red-50 p-4 rounded-lg">
                                <h4 className="text-sm font-semibold text-red-700 mb-2">⚠️ Red Flags Identified</h4>
                                <ul className="list-disc list-inside text-sm text-red-700 space-y-1 mb-3">
                                    {diagnosis.red_flags.map((flag, i) => (
                                        <li key={i}>{flag}</li>
                                    ))}
                                </ul>
                                <p className="text-xs text-red-600 italic">
                                    These findings warrant clinical attention. This is informational only — not medical advice.
                                </p>
                            </div>
                        )}
                    </div>
                </div>
            )}
        </div>
    );
}

// Wrapper with Suspense for useSearchParams
export default function DiagnosePage() {
    return (
        <Suspense fallback={
            <div className="min-h-screen flex items-center justify-center">
                <div className="w-12 h-12 border-4 border-blue-200 border-t-blue-600 rounded-full animate-spin"></div>
            </div>
        }>
            <DiagnoseContent />
        </Suspense>
    );
}
