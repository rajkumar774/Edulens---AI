import axios from 'axios';

const API_BASE = '/api';

const api = axios.create({
    baseURL: API_BASE,
    timeout: 60000, // 60s for AI processing
});

// ===== Upload =====
export async function uploadFile(file, studentName = 'Demo Student', testName = 'Test', subject = 'General') {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('student_name', studentName);
    formData.append('test_name', testName);
    formData.append('subject', subject);

    const { data } = await api.post('/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
    });
    return data;
}

// ===== Analysis =====
export async function getAnalysis(studentId, attemptId = null) {
    const params = attemptId ? { attempt_id: attemptId } : {};
    const { data } = await api.get(`/analysis/${studentId}`, { params });
    return data;
}

// ===== Plan =====
export async function getPlan(attemptId) {
    const { data } = await api.get(`/plan/${attemptId}`);
    return data;
}

// ===== Students =====
export async function getStudents() {
    const { data } = await api.get('/students');
    return data;
}

// ===== Attempts =====
export async function getAttempts(studentId) {
    const { data } = await api.get(`/attempts/${studentId}`);
    return data;
}

export default api;
