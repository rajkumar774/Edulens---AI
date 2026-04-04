import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import {
    RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis,
    LineChart, Line as RLine, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
    BarChart, Bar, Cell,
} from 'recharts';
import toast from 'react-hot-toast';
import KnowledgeGalaxy from '../components/KnowledgeGalaxy';
import { getAnalysis, getPlan, getAttempts } from '../services/api';

/* ─── constants ──────────────────────────────────────────── */
const CLASS_COLORS = {
    critical: '#f87171',
    needs_work: '#fbbf24',
    stable: '#4ade80',
    mastered: '#2dd4bf',
};

const CLASS_LABELS = {
    critical: 'Critical Gap',
    needs_work: 'Needs Work',
    stable: 'Stable',
    mastered: 'Mastered',
};

const TABS = [
    { id: 'galaxy', label: '🌌 Galaxy' },
    { id: 'charts', label: '📊 Analysis' },
    { id: 'plan', label: '📅 Study Plan' },
];

const TOOLTIP_STYLE = {
    background: '#0f172a',
    border: '1px solid rgba(148,163,184,0.15)',
    borderRadius: '12px',
    color: '#f1f5f9',
    fontSize: '12px',
};

/* ─── helpers ────────────────────────────────────────────── */
function SectionTitle({ children }) {
    return (
        <h2 className="text-lg sm:text-xl font-bold text-white tracking-tight mb-4">{children}</h2>
    );
}

function Card({ children, className = '' }) {
    return (
        <div className={`glass-card p-5 sm:p-6 ${className}`}>{children}</div>
    );
}

/* ─── page ───────────────────────────────────────────────── */
export default function Dashboard() {
    const { studentId, attemptId } = useParams();
    const navigate = useNavigate();

    const [analysis, setAnalysis] = useState(null);
    const [plan, setPlan] = useState(null);
    const [attempts, setAttempts] = useState([]);
    const [loading, setLoading] = useState(true);
    const [activeTab, setActiveTab] = useState('galaxy');
    const [selectedConcept, setSelectedConcept] = useState(null);

    useEffect(() => { loadData(); }, [studentId, attemptId]);

    const loadData = async () => {
        setLoading(true);
        try {
            const [analysisRes, attemptsRes] = await Promise.all([
                getAnalysis(studentId, attemptId || null),
                getAttempts(studentId),
            ]);
            setAnalysis(analysisRes);
            setAttempts(attemptsRes);
            try {
                const planRes = await getPlan(analysisRes.attempt_id);
                setPlan(planRes);
            } catch { setPlan(null); }
        } catch {
            toast.error('Failed to load analysis data');
        } finally {
            setLoading(false);
        }
    };

    /* ── loading state ── */
    if (loading) {
        return (
            <div className="min-h-screen flex items-center justify-center bg-galaxy">
                <motion.div
                    animate={{ rotate: 360 }}
                    transition={{ duration: 2, repeat: Infinity, ease: 'linear' }}
                    className="w-14 h-14 border-4 border-sky-500/20 border-t-sky-500 rounded-full"
                />
            </div>
        );
    }

    /* ── empty state ── */
    if (!analysis) {
        return (
            <div className="min-h-screen flex items-center justify-center bg-galaxy p-6">
                <Card className="text-center max-w-sm w-full">
                    <span className="text-5xl block mb-4">📭</span>
                    <p className="text-slate-400 mb-6">No analysis data found</p>
                    <button onClick={() => navigate('/')} className="px-6 py-2.5 rounded-xl bg-sky-500/15 text-sky-400 hover:bg-sky-500/25 transition-colors text-sm font-medium">
                        ← Back to Upload
                    </button>
                </Card>
            </div>
        );
    }

    const { student, concept_scores, summary, percentage, test_name, marks_obtained, total_marks } = analysis;

    /* ── derived chart data ── */
    const radarData = concept_scores.map((cs) => ({
        concept: (cs.concept || cs.topic).slice(0, 14),
        score: cs.weighted_score || cs.score,
        fullMark: 100,
    }));

    const progressData = attempts.map((a) => ({
        test: (a.test_name || 'Test').slice(0, 12),
        percentage: a.percentage,
        date: a.created_at?.split('T')[0],
    }));

    const topicGroups = {};
    concept_scores.forEach((cs) => {
        if (!topicGroups[cs.topic]) topicGroups[cs.topic] = [];
        topicGroups[cs.topic].push(cs);
    });

    /* ── render ── */
    return (
        <div className="min-h-screen bg-galaxy">

            {/* ══ Sticky Header ══ */}
            <header className="sticky top-0 z-50 border-b border-slate-800/60 backdrop-blur-xl bg-slate-900/50">
                <div className="w-full px-4 sm:px-8 lg:px-12">

                    {/* top row */}
                    <div className="flex items-center justify-between gap-4 h-16">

                        {/* left: back + title */}
                        <div className="flex items-center gap-3 min-w-0">
                            <button
                                onClick={() => navigate('/')}
                                className="flex items-center gap-1.5 text-slate-400 hover:text-sky-400 transition-colors text-sm font-medium shrink-0"
                            >
                                ← <span className="hidden sm:inline">Upload</span>
                            </button>
                            <div className="h-5 w-px bg-slate-700 shrink-0" />
                            <div className="min-w-0">
                                <h1 className="text-base sm:text-lg font-bold text-transparent bg-gradient-to-r from-sky-400 to-violet-400 bg-clip-text truncate">
                                    EduLens AI
                                </h1>
                                <p className="text-xs text-slate-500 truncate">{student.name} · {test_name}</p>
                            </div>
                        </div>

                        {/* right: score + badges */}
                        <div className="flex items-center gap-3 shrink-0">
                            <div className="text-right">
                                <p className="text-2xl font-black text-white leading-none">{percentage}%</p>
                                <p className="text-[11px] text-slate-500 mt-0.5">{marks_obtained}/{total_marks} marks</p>
                            </div>
                            <div className="flex items-center gap-1">
                                {Object.entries(summary).map(([cls, count]) =>
                                    count > 0 ? (
                                        <span
                                            key={cls}
                                            title={CLASS_LABELS[cls]}
                                            className={`badge-${cls.replace('_', '-')} text-[11px] font-mono px-2 py-0.5 rounded-full inline-flex items-center justify-center min-w-[26px]`}
                                        >
                                            {count}
                                        </span>
                                    ) : null
                                )}
                            </div>
                        </div>
                    </div>

                    {/* Tab nav row */}
                    <div className="flex items-center gap-1 py-3">
                        <div className="flex items-center gap-2 bg-slate-800/60 rounded-2xl p-1.5 border border-slate-700/50">
                            {TABS.map((tab) => (
                                <button
                                    key={tab.id}
                                    onClick={() => setActiveTab(tab.id)}
                                    className={`px-7 sm:px-10 py-3.5 text-sm sm:text-base font-bold rounded-xl transition-all duration-200 ${activeTab === tab.id
                                        ? 'bg-gradient-to-r from-sky-500/25 to-violet-500/25 text-sky-300 border border-sky-500/30 shadow-md'
                                        : 'text-slate-400 hover:text-slate-100 hover:bg-slate-700/40'
                                        }`}
                                >
                                    {tab.label}
                                </button>
                            ))}
                        </div>
                    </div>
                </div>
            </header>

            {/* ══ Main ══ */}
            <main className="w-full px-4 sm:px-8 lg:px-12 py-8">
                <AnimatePresence mode="wait">

                    {/* ── Tab: Galaxy ── */}
                    {activeTab === 'galaxy' && (
                        <motion.div
                            key="galaxy"
                            initial={{ opacity: 0, y: 16 }}
                            animate={{ opacity: 1, y: 0 }}
                            exit={{ opacity: 0, y: -8 }}
                            transition={{ duration: 0.25 }}
                            className="space-y-6"
                        >
                            {/* 3-D Galaxy canvas */}
                            <div className="glass-card overflow-hidden" style={{ height: 'clamp(360px, 55vh, 640px)' }}>
                                <div className="px-5 py-4 border-b border-slate-700/50 bg-slate-900/30 backdrop-blur-md">
                                    <h2 className="text-base font-bold text-white flex items-center gap-2">🌌 Your Knowledge Galaxy</h2>
                                    <p className="text-xs text-slate-400 mt-0.5">Each star is a concept. Brighter = mastered. Red pulsing = critical gap.</p>
                                </div>
                                <div className="relative w-full" style={{ height: 'calc(100% - 60px)' }}>
                                    <KnowledgeGalaxy concepts={concept_scores} onSelectConcept={setSelectedConcept} />
                                </div>
                            </div>

                            {/* Selected concept detail */}
                            <AnimatePresence>
                                {selectedConcept && (
                                    <motion.div
                                        initial={{ opacity: 0, height: 0 }}
                                        animate={{ opacity: 1, height: 'auto' }}
                                        exit={{ opacity: 0, height: 0 }}
                                    >
                                        <Card>
                                            <div className="flex items-start justify-between gap-4 mb-4">
                                                <h3 className="text-base font-bold text-white">
                                                    {selectedConcept.concept || selectedConcept.topic}
                                                </h3>
                                                <button
                                                    onClick={() => setSelectedConcept(null)}
                                                    className="text-slate-500 hover:text-slate-300 transition-colors text-lg leading-none shrink-0"
                                                >
                                                    ×
                                                </button>
                                            </div>
                                            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                                                <div>
                                                    <p className="text-xs text-slate-500 mb-1">Score</p>
                                                    <p className="text-2xl font-bold" style={{ color: CLASS_COLORS[selectedConcept.classification] }}>
                                                        {selectedConcept.score}%
                                                    </p>
                                                </div>
                                                <div>
                                                    <p className="text-xs text-slate-500 mb-1">Status</p>
                                                    <span className={`badge-${selectedConcept.classification?.replace('_', '-')} inline-block px-3 py-1 rounded-full text-xs font-semibold mt-0.5`}>
                                                        {CLASS_LABELS[selectedConcept.classification]}
                                                    </span>
                                                </div>
                                                <div>
                                                    <p className="text-xs text-slate-500 mb-1">Prerequisite</p>
                                                    <p className="text-sm text-rose-400">{selectedConcept.prerequisite_concept || 'None (foundational)'}</p>
                                                </div>
                                                <div>
                                                    <p className="text-xs text-slate-500 mb-1">Trend</p>
                                                    <p className="text-sm mt-0.5">
                                                        {selectedConcept.trend === 'improving' ? '📈 Improving'
                                                            : selectedConcept.trend === 'declining' ? '📉 Declining'
                                                                : '➡️ Stable'}
                                                    </p>
                                                </div>
                                            </div>
                                            {selectedConcept.is_root_cause && (
                                                <div className="mt-4 p-3.5 rounded-xl bg-rose-500/10 border border-rose-500/20">
                                                    <p className="text-sm text-rose-400">
                                                        ⚠️ <strong>Root Cause Identified:</strong> This is a foundational gap affecting other areas. Fix this first for maximum improvement.
                                                    </p>
                                                </div>
                                            )}
                                        </Card>
                                    </motion.div>
                                )}
                            </AnimatePresence>

                            {/* Concept grid */}
                            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                                {concept_scores.map((cs, i) => (
                                    <motion.button
                                        key={i}
                                        initial={{ opacity: 0, y: 16 }}
                                        animate={{ opacity: 1, y: 0 }}
                                        transition={{ delay: i * 0.04 }}
                                        onClick={() => setSelectedConcept(cs)}
                                        className="glass-card p-5 text-left hover-lift focus:outline-none focus-visible:ring-2 focus-visible:ring-sky-500 rounded-[20px]"
                                    >
                                        <div className="flex items-start justify-between gap-2 mb-2">
                                            <h4 className="text-sm font-semibold text-white leading-snug">
                                                {cs.concept || cs.topic}
                                            </h4>
                                            <span className={`badge-${cs.classification?.replace('_', '-')} text-xs font-mono px-2.5 py-0.5 rounded-full shrink-0`}>
                                                {cs.score}%
                                            </span>
                                        </div>
                                        <p className="text-xs text-slate-500 mb-3">{cs.topic} · {cs.subtopic}</p>
                                        <div className="h-1.5 bg-slate-800 rounded-full overflow-hidden">
                                            <motion.div
                                                initial={{ width: 0 }}
                                                animate={{ width: `${cs.score}%` }}
                                                transition={{ delay: i * 0.04 + 0.3, duration: 0.7 }}
                                                className="h-full rounded-full"
                                                style={{ background: CLASS_COLORS[cs.classification] }}
                                            />
                                        </div>
                                    </motion.button>
                                ))}
                            </div>
                        </motion.div>
                    )}

                    {/* ── Tab: Charts ── */}
                    {activeTab === 'charts' && (
                        <motion.div
                            key="charts"
                            initial={{ opacity: 0, y: 16 }}
                            animate={{ opacity: 1, y: 0 }}
                            exit={{ opacity: 0, y: -8 }}
                            transition={{ duration: 0.25 }}
                            className="space-y-6"
                        >
                            {/* Radar + Line */}
                            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                                <Card>
                                    <SectionTitle>📡 Concept Radar</SectionTitle>
                                    <ResponsiveContainer width="100%" height={300}>
                                        <RadarChart outerRadius={110} data={radarData}>
                                            <PolarGrid stroke="#1e293b" />
                                            <PolarAngleAxis dataKey="concept" tick={{ fill: '#94a3b8', fontSize: 10 }} />
                                            <PolarRadiusAxis tick={{ fill: '#475569', fontSize: 9 }} domain={[0, 100]} />
                                            <Radar name="Score" dataKey="score" stroke="#38bdf8" fill="#38bdf8" fillOpacity={0.2} strokeWidth={2} />
                                        </RadarChart>
                                    </ResponsiveContainer>
                                </Card>

                                <Card>
                                    <SectionTitle>📈 Progress Over Time</SectionTitle>
                                    {progressData.length > 1 ? (
                                        <ResponsiveContainer width="100%" height={300}>
                                            <LineChart data={progressData}>
                                                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                                                <XAxis dataKey="test" tick={{ fill: '#94a3b8', fontSize: 10 }} />
                                                <YAxis domain={[0, 100]} tick={{ fill: '#94a3b8', fontSize: 10 }} />
                                                <Tooltip contentStyle={TOOLTIP_STYLE} />
                                                <RLine type="monotone" dataKey="percentage" stroke="#a78bfa" strokeWidth={2.5} dot={{ fill: '#a78bfa', r: 4 }} activeDot={{ r: 7, fill: '#c4b5fd' }} />
                                            </LineChart>
                                        </ResponsiveContainer>
                                    ) : (
                                        <div className="h-[300px] flex flex-col items-center justify-center gap-3 text-slate-500 text-sm">
                                            <span className="text-4xl">📊</span>
                                            Upload more tests to see progress trends
                                        </div>
                                    )}
                                </Card>
                            </div>

                            {/* Heatmap */}
                            <Card>
                                <SectionTitle>🔥 Topic Heatmap</SectionTitle>
                                <div className="space-y-5">
                                    {Object.entries(topicGroups).map(([topic, concepts]) => (
                                        <div key={topic}>
                                            <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">{topic}</p>
                                            <div className="flex flex-wrap gap-2">
                                                {concepts.map((cs, i) => (
                                                    <button
                                                        key={i}
                                                        onClick={() => { setSelectedConcept(cs); setActiveTab('galaxy'); }}
                                                        className="px-3 py-1.5 rounded-lg text-xs font-medium transition-all hover:scale-105 active:scale-95"
                                                        style={{
                                                            background: `${CLASS_COLORS[cs.classification]}22`,
                                                            color: CLASS_COLORS[cs.classification],
                                                            border: `1px solid ${CLASS_COLORS[cs.classification]}44`,
                                                        }}
                                                    >
                                                        {cs.concept || cs.subtopic} · {cs.score}%
                                                    </button>
                                                ))}
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            </Card>

                            {/* Bar chart */}
                            <Card>
                                <SectionTitle>📊 Concept Scores</SectionTitle>
                                <ResponsiveContainer width="100%" height={280}>
                                    <BarChart data={radarData} barSize={28}>
                                        <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                                        <XAxis dataKey="concept" tick={{ fill: '#94a3b8', fontSize: 10 }} />
                                        <YAxis domain={[0, 100]} tick={{ fill: '#94a3b8', fontSize: 10 }} />
                                        <Tooltip contentStyle={TOOLTIP_STYLE} />
                                        <Bar dataKey="score" radius={[6, 6, 0, 0]}>
                                            {radarData.map((_, index) => {
                                                const cs = concept_scores[index];
                                                return <Cell key={index} fill={CLASS_COLORS[cs?.classification] || '#475569'} />;
                                            })}
                                        </Bar>
                                    </BarChart>
                                </ResponsiveContainer>
                            </Card>
                        </motion.div>
                    )}

                    {/* ── Tab: Study Plan ── */}
                    {activeTab === 'plan' && (
                        <motion.div
                            key="plan"
                            initial={{ opacity: 0, y: 16 }}
                            animate={{ opacity: 1, y: 0 }}
                            exit={{ opacity: 0, y: -8 }}
                            transition={{ duration: 0.25 }}
                            className="w-full space-y-10"
                        >
                            {/* Header */}
                            <div>
                                <h2 className="text-2xl font-black text-white mb-1">📅 7-Day Revision Plan</h2>
                                <p className="text-sm text-slate-400">AI-generated, ordered by prerequisite dependencies — fix foundations first.</p>
                            </div>

                            {plan && plan.plan && plan.plan.length > 0 ? (
                                <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
                                    {plan.plan.map((day, i) => (
                                        <motion.div
                                            key={i}
                                            initial={{ opacity: 0, y: 16 }}
                                            animate={{ opacity: 1, y: 0 }}
                                            transition={{ delay: i * 0.08 }}
                                            className="glass-card p-7 border-l-4 hover-lift flex flex-col gap-5"
                                            style={{ borderLeftColor: i < 2 ? '#f87171' : i < 5 ? '#fbbf24' : '#4ade80' }}
                                        >
                                            {/* Day header */}
                                            <div className="flex items-center justify-between gap-3">
                                                <h4 className="text-lg font-black text-white tracking-tight">Day {day.day}</h4>
                                                <span className="text-xs text-slate-400 bg-slate-800/80 px-3 py-1.5 rounded-full border border-slate-700 shrink-0">
                                                    {day.time_allocation}
                                                </span>
                                            </div>

                                            {/* Concept tags */}
                                            <div className="flex flex-wrap gap-2">
                                                {day.concepts.map((c, j) => (
                                                    <span key={j} className="text-xs font-semibold px-3 py-1.5 rounded-full bg-sky-500/12 text-sky-400 border border-sky-500/25">
                                                        {c}
                                                    </span>
                                                ))}
                                            </div>

                                            {/* Activities */}
                                            <ul className="space-y-3 flex-1">
                                                {day.activities.map((a, j) => (
                                                    <li key={j} className="text-sm text-slate-300 flex items-start gap-2.5 leading-relaxed">
                                                        <span className="text-sky-400 mt-0.5 shrink-0 text-base">•</span>
                                                        {a}
                                                    </li>
                                                ))}
                                            </ul>

                                            {/* Reasoning */}
                                            {day.reasoning && (
                                                <p className="text-xs text-slate-500 italic border-t border-slate-700/50 pt-4 leading-relaxed">
                                                    💡 {day.reasoning}
                                                </p>
                                            )}
                                        </motion.div>
                                    ))}
                                </div>
                            ) : (
                                <div className="glass-card text-center py-20">
                                    <span className="text-5xl block mb-4">📝</span>
                                    <p className="text-slate-400">Plan will be generated with AI analysis</p>
                                </div>
                            )}

                            {/* Resources */}
                            {plan && plan.resources && plan.resources.length > 0 && (
                                <div className="space-y-4">
                                    <h2 className="text-xl font-bold text-white">📚 Recommended Resources</h2>
                                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                                        {plan.resources.map((r, i) => (
                                            <motion.div
                                                key={i}
                                                initial={{ opacity: 0, y: 10 }}
                                                animate={{ opacity: 1, y: 0 }}
                                                transition={{ delay: i * 0.05 }}
                                                className="glass-card p-5 hover-lift"
                                            >
                                                <div className="flex items-start gap-3">
                                                    <span className="text-2xl shrink-0">
                                                        {r.resource_type === 'video' ? '🎬' : r.resource_type === 'practice' ? '✏️' : '📖'}
                                                    </span>
                                                    <div className="min-w-0">
                                                        <h4 className="text-sm font-semibold text-white truncate">{r.title}</h4>
                                                        <p className="text-xs text-violet-400 mt-0.5">{r.concept}</p>
                                                        <p className="text-xs text-slate-500 mt-1 leading-relaxed">{r.why_this_helps}</p>
                                                        <p className="text-xs text-slate-600 mt-1.5">⏱ {r.estimated_time_minutes} min · {r.resource_type}</p>
                                                    </div>
                                                </div>
                                            </motion.div>
                                        ))}
                                    </div>
                                </div>
                            )}
                        </motion.div>
                    )}
                </AnimatePresence>
            </main>
        </div>
    );
}
