import { useState, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { useDropzone } from 'react-dropzone';
import { motion, AnimatePresence } from 'framer-motion';
import toast from 'react-hot-toast';
import { uploadFile, getStudents } from '../services/api';

const FILE_ICONS = {
    csv: '📊',
    pdf: '📄',
    image: '🖼️',
};

const FEATURES = [
    {
        icon: '🌌',
        title: '3D Knowledge Galaxy',
        desc: 'Navigate every concept as a star — mastery determines brightness.',
    },
    {
        icon: '🔍',
        title: 'Root Cause Tracing',
        desc: 'Traces why you scored low — not just where, but the root gap.',
    },
    {
        icon: '📅',
        title: 'AI Study Plan',
        desc: '7-day prerequisite-ordered plan built by Gemini AI.',
    },
];

export default function UploadPage() {
    const navigate = useNavigate();
    const [file, setFile] = useState(null);
    const [uploading, setUploading] = useState(false);
    const [progress, setProgress] = useState(0);
    const [studentName, setStudentName] = useState('');
    const [testName, setTestName] = useState('');
    const [subject, setSubject] = useState('');

    const onDrop = useCallback((acceptedFiles) => {
        if (acceptedFiles.length > 0) setFile(acceptedFiles[0]);
    }, []);

    const { getRootProps, getInputProps, isDragActive } = useDropzone({
        onDrop,
        accept: {
            'text/csv': ['.csv'],
            'application/pdf': ['.pdf'],
            'image/*': ['.png', '.jpg', '.jpeg'],
        },
        maxFiles: 1,
        maxSize: 10 * 1024 * 1024,
    });

    const getFileType = (filename) => {
        const ext = filename.split('.').pop().toLowerCase();
        if (ext === 'csv') return 'csv';
        if (ext === 'pdf') return 'pdf';
        return 'image';
    };

    const handleUpload = async () => {
        if (!file) return;
        setUploading(true);
        setProgress(10);
        const progressInterval = setInterval(() => {
            setProgress((p) => Math.min(p + 15, 85));
        }, 500);
        try {
            const result = await uploadFile(file, studentName || 'Demo Student', testName || 'Test', subject || 'General');
            clearInterval(progressInterval);
            setProgress(100);
            toast.success(result.message);
            setTimeout(() => navigate(`/dashboard/${result.student_id}/${result.upload_id}`), 800);
        } catch (err) {
            clearInterval(progressInterval);
            setProgress(0);
            setUploading(false);
            toast.error(err.response?.data?.detail || 'Upload failed. Please try again.');
        }
    };

    const handleDemoMode = async () => {
        try {
            const students = await getStudents();
            if (students.length > 0) {
                navigate(`/dashboard/${students[0].id}`);
            } else {
                toast.error('No demo data found. Please seed the database first.');
            }
        } catch {
            toast.error('Backend not running. Start the backend server first.');
        }
    };

    return (
        <div className="relative min-h-screen flex flex-col bg-galaxy overflow-x-hidden">
            {/* Ambient orbs */}
            <div aria-hidden className="pointer-events-none fixed inset-0 overflow-hidden">
                <div className="absolute top-[-20%] left-[-10%] w-[600px] h-[600px] rounded-full bg-sky-600/10 blur-[120px]" />
                <div className="absolute bottom-[-20%] right-[-10%] w-[500px] h-[500px] rounded-full bg-violet-600/10 blur-[120px]" />
            </div>

            {/* Page content  */}
            <main className="relative z-10 flex flex-col items-center justify-center min-h-screen px-4 sm:px-6 lg:px-8 py-16 gap-12">

                {/* ── Hero Text ── */}
                <motion.div
                    initial={{ opacity: 0, y: -24 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.8 }}
                    className="text-center max-w-3xl"
                >
                    <h1 className="text-5xl sm:text-6xl lg:text-7xl font-black tracking-tight bg-gradient-to-r from-sky-400 via-violet-400 to-teal-400 bg-clip-text text-transparent mb-4 leading-[1.1]">
                        EduLens AI
                    </h1>
                    <p className="text-lg sm:text-xl text-slate-400 font-light leading-relaxed max-w-xl mx-auto">
                        See your knowledge galaxy. Find the gaps. Seal them before exam day.
                    </p>
                </motion.div>

                {/* ── Upload Card ── */}
                <motion.div
                    initial={{ opacity: 0, scale: 0.96 }}
                    animate={{ opacity: 1, scale: 1 }}
                    transition={{ duration: 0.6, delay: 0.2 }}
                    className="w-full max-w-xl"
                >
                    <div className="glass-card p-8 sm:p-10 flex flex-col gap-6">

                        {/* Dropzone */}
                        <div
                            {...getRootProps()}
                            className={`dropzone flex flex-col items-center justify-center gap-3 p-8 sm:p-12 text-center cursor-pointer select-none ${isDragActive ? 'active' : ''}`}
                        >
                            <input {...getInputProps()} />
                            <AnimatePresence mode="wait">
                                {file ? (
                                    <motion.div
                                        key="file"
                                        initial={{ opacity: 0, scale: 0.85 }}
                                        animate={{ opacity: 1, scale: 1 }}
                                        exit={{ opacity: 0, scale: 0.85 }}
                                        className="flex flex-col items-center gap-2"
                                    >
                                        <span className="text-5xl">{FILE_ICONS[getFileType(file.name)] || '📁'}</span>
                                        <p className="text-base font-semibold text-sky-400 truncate max-w-[220px]">{file.name}</p>
                                        <p className="text-xs text-slate-500">{(file.size / 1024).toFixed(1)} KB · Click to change</p>
                                    </motion.div>
                                ) : (
                                    <motion.div
                                        key="empty"
                                        initial={{ opacity: 0 }}
                                        animate={{ opacity: 1 }}
                                        exit={{ opacity: 0 }}
                                        className="flex flex-col items-center gap-2"
                                    >
                                        <span className="text-5xl">🌌</span>
                                        <p className="text-base font-medium text-slate-300">
                                            {isDragActive ? 'Drop your file here...' : 'Drag & drop your test results'}
                                        </p>
                                        <p className="text-xs text-slate-500">CSV, PDF, PNG or JPG · Max 10 MB</p>
                                    </motion.div>
                                )}
                            </AnimatePresence>
                        </div>

                        {/* Fields (revealed when file selected) */}
                        <AnimatePresence>
                            {file && (
                                <motion.div
                                    initial={{ opacity: 0, height: 0 }}
                                    animate={{ opacity: 1, height: 'auto' }}
                                    exit={{ opacity: 0, height: 0 }}
                                    className="overflow-hidden"
                                >
                                    <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                                        {[
                                            { ph: 'Student Name', val: studentName, set: setStudentName },
                                            { ph: 'Test Name', val: testName, set: setTestName },
                                            { ph: 'Subject', val: subject, set: setSubject },
                                        ].map(({ ph, val, set }) => (
                                            <input
                                                key={ph}
                                                type="text"
                                                placeholder={ph}
                                                value={val}
                                                onChange={(e) => set(e.target.value)}
                                                className="bg-slate-800/60 border border-slate-700 rounded-xl px-4 py-3 text-sm text-slate-200 placeholder-slate-500 focus:border-sky-500 focus:outline-none transition-colors w-full"
                                            />
                                        ))}
                                    </div>
                                </motion.div>
                            )}
                        </AnimatePresence>

                        {/* Upload button */}
                        <AnimatePresence>
                            {file && (
                                <motion.button
                                    initial={{ opacity: 0 }}
                                    animate={{ opacity: 1 }}
                                    exit={{ opacity: 0 }}
                                    whileHover={{ scale: 1.02 }}
                                    whileTap={{ scale: 0.98 }}
                                    onClick={handleUpload}
                                    disabled={uploading}
                                    className="w-full py-4 rounded-xl font-semibold text-base bg-gradient-to-r from-sky-500 to-violet-500 hover:from-sky-400 hover:to-violet-400 text-white disabled:opacity-50 transition-all shadow-lg shadow-sky-500/20"
                                >
                                    {uploading ? (
                                        <span className="flex items-center justify-center gap-3">
                                            <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                                                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                                                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                                            </svg>
                                            Analyzing… {progress}%
                                        </span>
                                    ) : '🔭 Analyze My Knowledge Galaxy'}
                                </motion.button>
                            )}
                        </AnimatePresence>

                        {/* Progress bar */}
                        <AnimatePresence>
                            {uploading && (
                                <motion.div
                                    initial={{ opacity: 0 }}
                                    animate={{ opacity: 1 }}
                                    exit={{ opacity: 0 }}
                                    className="h-2 bg-slate-800 rounded-full overflow-hidden"
                                >
                                    <motion.div
                                        animate={{ width: `${progress}%` }}
                                        transition={{ duration: 0.3 }}
                                        className="h-full bg-gradient-to-r from-sky-500 to-violet-500 rounded-full"
                                    />
                                </motion.div>
                            )}
                        </AnimatePresence>

                        {/* Divider */}
                        <div className="flex items-center gap-4">
                            <div className="flex-1 h-px bg-slate-700/60" />
                            <span className="text-xs text-slate-500 uppercase tracking-widest">or</span>
                            <div className="flex-1 h-px bg-slate-700/60" />
                        </div>

                        {/* Demo button */}
                        <motion.button
                            whileHover={{ scale: 1.02 }}
                            whileTap={{ scale: 0.98 }}
                            onClick={handleDemoMode}
                            className="w-full py-3.5 rounded-xl font-medium text-slate-300 bg-slate-800/60 border border-slate-700 hover:border-violet-500/60 hover:text-violet-300 transition-all text-sm"
                        >
                            🎯 Explore Demo Dashboard
                        </motion.button>
                    </div>
                </motion.div>

                {/* ── Feature Cards ── */}
                <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.5 }}
                    className="w-full max-w-3xl grid grid-cols-1 sm:grid-cols-3 gap-4"
                >
                    {FEATURES.map((f, i) => (
                        <motion.div
                            key={f.title}
                            initial={{ opacity: 0, y: 16 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ delay: 0.6 + i * 0.12 }}
                            className="glass-card p-6 text-center flex flex-col items-center gap-3 hover-lift"
                        >
                            <span className="text-3xl">{f.icon}</span>
                            <h3 className="text-sm font-semibold text-slate-200">{f.title}</h3>
                            <p className="text-xs text-slate-400 leading-relaxed">{f.desc}</p>
                        </motion.div>
                    ))}
                </motion.div>
            </main>
        </div>
    );
}
