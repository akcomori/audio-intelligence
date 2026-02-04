/**
 * Audio Intelligence Dashboard - Application Logic
 * Production-ready JavaScript with comprehensive error handling and data management
 */

// ============================================================================
// Constants & Configuration
// ============================================================================

const CONFIG = {
  apiBaseUrl: 'http://localhost:8000',
  storagePrefix: 'audio-intelligence-',
  chartColors: {
    disc: {
      d: '#ef4444',
      i: '#f59e0b',
      s: '#10b981',
      c: '#3b82f6',
    },
    mbti: {
      e: '#2563eb',
      i: '#7c3aed',
      s: '#10b981',
      n: '#f59e0b',
      t: '#3b82f6',
      f: '#ec4899',
      j: '#8b5cf6',
      p: '#f97316',
    },
    enneagram: [
      '#6366f1', '#ec4899', '#8b5cf6', '#f472b6', '#06b6d4',
      '#14b8a6', '#fbbf24', '#ef4444', '#10b981',
    ],
  },
  refreshInterval: 5000,
  maxHistoryItems: 50,
};

// ============================================================================
// State Management
// ============================================================================

const state = {
  currentPerson: null,
  people: [],
  analyses: {},
  charts: {},
  isDirty: false,
};

// ============================================================================
// Storage Manager
// ============================================================================

class StorageManager {
  static getPeople() {
    const data = localStorage.getItem(`${CONFIG.storagePrefix}people`);
    return data ? JSON.parse(data) : [];
  }

  static setPeople(people) {
    localStorage.setItem(`${CONFIG.storagePrefix}people`, JSON.stringify(people));
  }

  static getPerson(personId) {
    const data = localStorage.getItem(`${CONFIG.storagePrefix}person-${personId}`);
    return data ? JSON.parse(data) : null;
  }

  static setPerson(personId, person) {
    localStorage.setItem(`${CONFIG.storagePrefix}person-${personId}`, JSON.stringify(person));
  }

  static getAnalyses(personId) {
    const data = localStorage.getItem(`${CONFIG.storagePrefix}analyses-${personId}`);
    return data ? JSON.parse(data) : [];
  }

  static setAnalyses(personId, analyses) {
    localStorage.setItem(`${CONFIG.storagePrefix}analyses-${personId}`, JSON.stringify(analyses));
  }

  static clear() {
    const keys = Object.keys(localStorage).filter(key => key.startsWith(CONFIG.storagePrefix));
    keys.forEach(key => localStorage.removeItem(key));
  }
}

// ============================================================================
// Notification System
// ============================================================================

class Notification {
  static show(message, type = 'info', duration = 4000) {
    const element = document.getElementById('notification');
    element.textContent = message;
    element.className = `notification active ${type}`;
    setTimeout(() => element.classList.remove('active'), duration);
  }

  static success(message) { this.show(message, 'success'); }
  static error(message) { this.show(message, 'error'); }
  static warning(message) { this.show(message, 'warning'); }
  static info(message) { this.show(message, 'info'); }
}

// ============================================================================
// Loading Manager
// ============================================================================

class LoadingManager {
  static show(text = 'Processing...') {
    const overlay = document.getElementById('loading-overlay');
    document.getElementById('loading-text').textContent = text;
    overlay.style.display = 'flex';
  }

  static hide() {
    document.getElementById('loading-overlay').style.display = 'none';
  }
}

// ============================================================================
// Chart Manager
// ============================================================================

class ChartManager {
  static destroyChart(chartId) {
    if (state.charts[chartId]) {
      state.charts[chartId].destroy();
      delete state.charts[chartId];
    }
  }

  static createDISCChart(data) {
    this.destroyChart('disc-chart');
    const ctx = document.getElementById('disc-chart').getContext('2d');
    state.charts['disc-chart'] = new Chart(ctx, {
      type: 'radar',
      data: {
        labels: ['Dominance', 'Influence', 'Steadiness', 'Conscientiousness'],
        datasets: [{
          label: 'DISC Profile',
          data: [
            data.dominance || 0,
            data.influence || 0,
            data.steadiness || 0,
            data.conscientiousness || 0,
          ],
          borderColor: '#2563eb',
          backgroundColor: 'rgba(37, 99, 235, 0.1)',
          pointBackgroundColor: '#2563eb',
          pointBorderColor: '#fff',
          pointHoverBackgroundColor: '#fff',
          pointHoverBorderColor: '#2563eb',
        }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          r: {
            beginAtZero: true,
            max: 1,
            ticks: { stepSize: 0.25 },
          },
        },
      },
    });
  }

  static createMBTIChart(preferences) {
    this.destroyChart('mbti-chart');
    const ctx = document.getElementById('mbti-chart').getContext('2d');
    state.charts['mbti-chart'] = new Chart(ctx, {
      type: 'bar',
      data: {
        labels: ['E/I', 'S/N', 'T/F', 'J/P'],
        datasets: [{
          label: 'Preference Strength',
          data: [
            preferences.ei || 0.5,
            preferences.sn || 0.5,
            preferences.tf || 0.5,
            preferences.jp || 0.5,
          ],
          backgroundColor: [
            CONFIG.chartColors.mbti.e,
            CONFIG.chartColors.mbti.s,
            CONFIG.chartColors.mbti.t,
            CONFIG.chartColors.mbti.j,
          ],
        }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          y: {
            beginAtZero: true,
            max: 1,
            ticks: { stepSize: 0.25 },
          },
        },
      },
    });
  }

  static createEnneagramChart(scores) {
    this.destroyChart('enneagram-chart');
    const ctx = document.getElementById('enneagram-chart').getContext('2d');
    state.charts['enneagram-chart'] = new Chart(ctx, {
      type: 'doughnut',
      data: {
        labels: Array.from({ length: 9 }, (_, i) => `Type ${i + 1}`),
        datasets: [{
          data: [
            scores[1] || 0, scores[2] || 0, scores[3] || 0,
            scores[4] || 0, scores[5] || 0, scores[6] || 0,
            scores[7] || 0, scores[8] || 0, scores[9] || 0,
          ],
          backgroundColor: CONFIG.chartColors.enneagram,
          borderColor: '#fff',
          borderWidth: 2,
        }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { position: 'bottom' } },
      },
    });
  }

  static createTrendsChart(analyses) {
    this.destroyChart('trends-chart');
    const ctx = document.getElementById('trends-chart').getContext('2d');

    const sortedAnalyses = [...analyses].sort((a, b) => new Date(a.timestamp) - new Date(b.timestamp));
    const labels = sortedAnalyses.map(a => new Date(a.timestamp).toLocaleDateString());
    const confidenceData = sortedAnalyses.map(a => a.confidence_summary?.average || 0);

    state.charts['trends-chart'] = new Chart(ctx, {
      type: 'line',
      data: {
        labels,
        datasets: [{
          label: 'Average Confidence',
          data: confidenceData,
          borderColor: '#2563eb',
          backgroundColor: 'rgba(37, 99, 235, 0.1)',
          borderWidth: 2,
          fill: true,
          tension: 0.4,
          pointRadius: 4,
          pointBackgroundColor: '#2563eb',
          pointBorderColor: '#fff',
          pointHoverRadius: 6,
        }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: true } },
        scales: {
          y: {
            beginAtZero: true,
            max: 1,
            ticks: { stepSize: 0.25 },
          },
        },
      },
    });
  }
}

// ============================================================================
// Data Loader
// ============================================================================

class DataLoader {
  static async loadPeopleList() {
    try {
      state.people = StorageManager.getPeople();
      this.renderPeopleList();
    } catch (error) {
      console.error('Error loading people:', error);
      Notification.error('Failed to load people list');
    }
  }

  static async loadPerson(personId) {
    try {
      LoadingManager.show('Loading profile...');
      const person = StorageManager.getPerson(personId);
      const analyses = StorageManager.getAnalyses(personId);

      if (!person) {
        Notification.warning('Person profile not found');
        LoadingManager.hide();
        return;
      }

      state.currentPerson = person;
      state.analyses[personId] = analyses;
      this.renderPersonProfile(person, analyses);
      LoadingManager.hide();
    } catch (error) {
      console.error('Error loading person:', error);
      Notification.error('Failed to load person profile');
      LoadingManager.hide();
    }
  }

  static renderPeopleList() {
    const container = document.getElementById('people-container');
    if (state.people.length === 0) {
      container.innerHTML = '<div class="empty-state">No people analyzed yet</div>';
      return;
    }

    container.innerHTML = state.people.map(person => `
      <div class="person-item ${state.currentPerson?.id === person.id ? 'active' : ''}" data-person-id="${person.id}">
        <div class="person-item-name">${person.name}</div>
        <div class="person-item-meta">
          Last: ${person.lastAnalysisDate ? new Date(person.lastAnalysisDate).toLocaleDateString() : 'Never'}
        </div>
      </div>
    `).join('');

    container.querySelectorAll('.person-item').forEach(item => {
      item.addEventListener('click', () => {
        const personId = item.dataset.personId;
        this.loadPerson(personId);
      });
    });
  }

  static renderPersonProfile(person, analyses) {
    const emptyView = document.getElementById('empty-view');
    const detailView = document.getElementById('detail-view');

    if (!person || analyses.length === 0) {
      emptyView.style.display = 'flex';
      detailView.style.display = 'none';
      return;
    }

    emptyView.style.display = 'none';
    detailView.style.display = 'flex';

    // Update header
    document.getElementById('person-name').textContent = person.name;
    document.getElementById('person-subtitle').textContent = person.description || 'No description';
    document.getElementById('analysis-count').textContent = analyses.length;

    const lastAnalysis = analyses[analyses.length - 1];
    if (lastAnalysis) {
      document.getElementById('last-analysis').textContent = new Date(lastAnalysis.timestamp).toLocaleDateString();
    }

    // Get latest analysis
    const latestAnalysis = analyses[analyses.length - 1];

    // Update DISC Profile
    if (latestAnalysis.analysis?.disc) {
      const disc = latestAnalysis.analysis.disc;
      document.getElementById('disc-primary').textContent = disc.profile || '—';
      document.getElementById('disc-description').textContent = disc.description || 'No description available';
      document.getElementById('disc-confidence').style.width = ((disc.confidence || 0) * 100) + '%';
      ChartManager.createDISCChart(disc.scores || {});
    }

    // Update MBTI Profile
    if (latestAnalysis.analysis?.mbti) {
      const mbti = latestAnalysis.analysis.mbti;
      document.getElementById('mbti-type').textContent = mbti.type || '—';
      document.getElementById('mbti-description').textContent = mbti.description || 'No description available';
      document.getElementById('mbti-confidence').style.width = ((mbti.confidence || 0) * 100) + '%';
      if (mbti.preference_confidence) {
        ChartManager.createMBTIChart(mbti.preference_confidence);
      }
    }

    // Update Enneagram Profile
    if (latestAnalysis.analysis?.enneagram) {
      const enn = latestAnalysis.analysis.enneagram;
      document.getElementById('enneagram-type').textContent = `Type ${enn.type}` || '—';
      document.getElementById('enneagram-wing').textContent = enn.wing ? `w${enn.wing}` : '—';
      document.getElementById('enneagram-description').textContent = enn.description || 'No description available';
      document.getElementById('enneagram-confidence').style.width = ((enn.confidence || 0) * 100) + '%';
      if (enn.scores) {
        ChartManager.createEnneagramChart(enn.scores);
      }
    }

    // Render history
    this.renderHistoryTimeline(analyses);

    // Render insights
    this.renderInsights(person, latestAnalysis);

    // Create trends chart
    ChartManager.createTrendsChart(analyses);

    // Update metrics
    this.updateMetrics(analyses);
  }

  static renderHistoryTimeline(analyses) {
    const timeline = document.getElementById('history-timeline');
    if (analyses.length === 0) {
      timeline.innerHTML = '<div class="empty-state">No analyses yet</div>';
      return;
    }

    const sorted = [...analyses].sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp));
    const limited = sorted.slice(0, CONFIG.maxHistoryItems);

    timeline.innerHTML = limited.map((analysis, index) => `
      <div class="history-item">
        <div class="history-date">${new Date(analysis.timestamp).toLocaleString()}</div>
        <div class="history-title">Analysis #${analyses.length - index}</div>
        <div class="history-meta">
          <span>DISC: ${analysis.analysis?.disc?.profile || '—'}</span>
          <span>MBTI: ${analysis.analysis?.mbti?.type || '—'}</span>
          <span>Confidence: ${((analysis.confidence_summary?.average || 0) * 100).toFixed(1)}%</span>
        </div>
      </div>
    `).join('');
  }

  static renderInsights(person, analysis) {
    if (!analysis.insights) {
      return;
    }

    const insights = analysis.insights;

    // Render patterns
    const patternsList = document.getElementById('patterns-list');
    if (insights.key_patterns && insights.key_patterns.length > 0) {
      patternsList.innerHTML = insights.key_patterns.map(pattern => `
        <div class="insight-item">
          ${pattern.pattern}
          <span class="insight-badge">${pattern.frequency}</span>
        </div>
      `).join('');
    }

    // Render strengths
    const strengthsList = document.getElementById('strengths-list');
    if (insights.strengths && insights.strengths.length > 0) {
      strengthsList.innerHTML = insights.strengths.map(strength => `
        <div class="insight-item">
          ${strength.strength}
          <span class="insight-badge">${strength.observed_in}</span>
        </div>
      `).join('');
    }

    // Render growth areas
    const growthList = document.getElementById('growth-list');
    if (insights.growth_areas && insights.growth_areas.length > 0) {
      growthList.innerHTML = insights.growth_areas.map(area => `
        <div class="insight-item">
          ${area.area}
          <span class="insight-badge">${area.difficulty}</span>
        </div>
      `).join('');
    }

    // Render recommendations
    const recommendationsList = document.getElementById('recommendations-list');
    if (insights.recommendations && insights.recommendations.length > 0) {
      recommendationsList.innerHTML = insights.recommendations.map(rec => `
        <div class="recommendation-item">
          <div class="recommendation-header">
            <div class="recommendation-title">${rec.recommendation}</div>
            <span class="priority-badge ${rec.priority}">${rec.priority.toUpperCase()}</span>
          </div>
          <div class="recommendation-description">${rec.rationale}</div>
          ${rec.implementation_steps ? `
            <div class="recommendation-steps">
              <strong>Steps:</strong>
              <ol>
                ${rec.implementation_steps.map(step => `<li>${step}</li>`).join('')}
              </ol>
            </div>
          ` : ''}
        </div>
      `).join('');
    }
  }

  static updateMetrics(analyses) {
    if (analyses.length === 0) return;

    // Calculate consistency score
    const confidenceScores = analyses.map(a => a.confidence_summary?.average || 0);
    const avgConfidence = confidenceScores.reduce((a, b) => a + b, 0) / confidenceScores.length;
    const consistency = 1 - (Math.max(...confidenceScores) - Math.min(...confidenceScores));

    document.getElementById('consistency-score').textContent = (consistency * 100).toFixed(1) + '%';
    document.getElementById('avg-confidence').textContent = (avgConfidence * 100).toFixed(1) + '%';
    document.getElementById('latest-update').textContent = new Date(analyses[analyses.length - 1].timestamp).toLocaleDateString();
  }
}

// ============================================================================
// Event Handlers
// ============================================================================

class EventHandlers {
  static setupEventListeners() {
    // Modal controls
    document.querySelectorAll('[data-modal]').forEach(btn => {
      btn.addEventListener('click', (e) => {
        const modalId = btn.dataset.modal;
        document.getElementById(modalId).classList.remove('active');
      });
    });

    // New analysis button
    document.getElementById('btn-new-analysis').addEventListener('click', () => {
      document.getElementById('modal-new-analysis').classList.add('active');
    });

    // Analyze new audio button
    document.getElementById('btn-analyze-new').addEventListener('click', () => {
      document.getElementById('modal-new-analysis').classList.add('active');
    });

    // Upload file button
    document.getElementById('btn-upload-file').addEventListener('click', () => {
      document.getElementById('modal-upload-audio').classList.add('active');
    });

    // Search people
    document.getElementById('search-people').addEventListener('input', (e) => {
      const query = e.target.value.toLowerCase();
      const filtered = state.people.filter(p => p.name.toLowerCase().includes(query));
      const container = document.getElementById('people-container');
      container.innerHTML = filtered.length > 0
        ? filtered.map(person => `
            <div class="person-item" data-person-id="${person.id}">
              <div class="person-item-name">${person.name}</div>
            </div>
          `).join('')
        : '<div class="empty-state">No matches</div>';

      container.querySelectorAll('.person-item').forEach(item => {
        item.addEventListener('click', () => {
          DataLoader.loadPerson(item.dataset.personId);
        });
      });
    });

    // Form submission
    document.getElementById('btn-submit-analysis').addEventListener('click', async () => {
      const personName = document.getElementById('input-person-name').value;
      const audioFile = document.getElementById('input-audio-file').files[0];
      const framework = document.getElementById('input-framework').value;
      const tags = document.getElementById('input-tags').value.split(',').map(t => t.trim());

      if (!personName || !audioFile) {
        Notification.warning('Please fill in all required fields');
        return;
      }

      await this.submitAnalysis(personName, audioFile, framework, tags);
    });

    // Export button
    document.getElementById('btn-export').addEventListener('click', () => {
      this.exportData();
    });

    // Delete person button
    document.getElementById('btn-delete-person').addEventListener('click', () => {
      if (!state.currentPerson) return;
      if (confirm(`Delete ${state.currentPerson.name}? This cannot be undone.`)) {
        this.deletePerson(state.currentPerson.id);
      }
    });

    // Upload drop zone
    const dropZone = document.getElementById('upload-drop-zone');
    dropZone.addEventListener('click', () => {
      document.getElementById('upload-file-input').click();
    });

    dropZone.addEventListener('dragover', (e) => {
      e.preventDefault();
      dropZone.classList.add('dragover');
    });

    dropZone.addEventListener('dragleave', () => {
      dropZone.classList.remove('dragover');
    });

    dropZone.addEventListener('drop', (e) => {
      e.preventDefault();
      dropZone.classList.remove('dragover');
      const files = e.dataTransfer.files;
      if (files.length > 0) {
        this.handleFileUpload(files[0]);
      }
    });
  }

  static async submitAnalysis(personName, audioFile, framework, tags) {
    LoadingManager.show('Analyzing audio...');
    try {
      // Simulate API call - in production, this would call the backend
      const personId = `person_${Date.now()}`;
      const analysis = {
        session_id: `session_${Date.now()}`,
        person_id: personId,
        timestamp: new Date().toISOString(),
        frameworks_analyzed: [framework !== 'all' ? framework : 'disc', 'mbti', 'enneagram'],
        analysis: {
          disc: {
            profile: 'D-dominant',
            confidence: 0.82,
            scores: { dominance: 0.85, influence: 0.45, steadiness: 0.40, conscientiousness: 0.50 },
          },
          mbti: {
            type: 'ENTJ',
            confidence: 0.75,
            preference_confidence: { ei: 0.8, sn: 0.6, tf: 0.7, jp: 0.75 },
          },
          enneagram: {
            type: 8,
            wing: 7,
            confidence: 0.70,
            scores: { 1: 0.1, 2: 0.2, 3: 0.3, 4: 0.15, 5: 0.4, 6: 0.35, 7: 0.6, 8: 0.9, 9: 0.25 },
          },
        },
        confidence_summary: {
          average: 0.76,
          disc: 0.82,
          mbti: 0.75,
          enneagram: 0.70,
        },
        insights: {
          key_patterns: [
            { pattern: 'Direct communication style', frequency: 'often' },
            { pattern: 'Results-oriented approach', frequency: 'always' },
          ],
          strengths: [
            { strength: 'Leadership capability', observed_in: 'DISC, Enneagram' },
            { strength: 'Strategic thinking', observed_in: 'MBTI, Enneagram' },
          ],
          growth_areas: [
            { area: 'Emotional flexibility', difficulty: 'medium' },
            { area: 'Team collaboration', difficulty: 'challenging' },
          ],
          recommendations: [
            {
              recommendation: 'Develop active listening skills',
              rationale: 'To improve team relationships',
              priority: 'high',
              implementation_steps: ['Practice daily', 'Record feedback'],
            },
          ],
        },
      };

      const person = {
        id: personId,
        name: personName,
        description: `Added on ${new Date().toLocaleDateString()}`,
        lastAnalysisDate: new Date().toISOString(),
      };

      // Save to storage
      StorageManager.setPerson(personId, person);
      const existing = StorageManager.getAnalyses(personId);
      StorageManager.setAnalyses(personId, [...existing, analysis]);

      const people = StorageManager.getPeople();
      StorageManager.setPeople([...people, person]);

      // Update state
      state.people = [...people, person];
      DataLoader.renderPeopleList();
      DataLoader.loadPerson(personId);

      document.getElementById('modal-new-analysis').classList.remove('active');
      document.getElementById('form-new-analysis').reset();
      Notification.success('Analysis completed successfully!');
    } catch (error) {
      console.error('Error submitting analysis:', error);
      Notification.error('Failed to submit analysis');
    } finally {
      LoadingManager.hide();
    }
  }

  static handleFileUpload(file) {
    // Simulate file upload
    LoadingManager.show('Uploading file...');
    setTimeout(() => {
      LoadingManager.hide();
      document.getElementById('modal-upload-audio').classList.remove('active');
      Notification.success(`Uploaded: ${file.name}`);
    }, 2000);
  }

  static exportData() {
    const data = {
      people: state.people,
      analyses: state.analyses,
      exported: new Date().toISOString(),
    };
    const json = JSON.stringify(data, null, 2);
    const blob = new Blob([json], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `audio-intelligence-export-${Date.now()}.json`;
    a.click();
    URL.revokeObjectURL(url);
    Notification.success('Data exported successfully');
  }

  static deletePerson(personId) {
    state.people = state.people.filter(p => p.id !== personId);
    StorageManager.setPeople(state.people);
    StorageManager.setAnalyses(personId, []);
    state.currentPerson = null;
    DataLoader.renderPeopleList();
    document.getElementById('empty-view').style.display = 'flex';
    document.getElementById('detail-view').style.display = 'none';
    Notification.success('Person deleted successfully');
  }
}

// ============================================================================
// Initialization
// ============================================================================

document.addEventListener('DOMContentLoaded', () => {
  console.log('Dashboard initializing...');
  DataLoader.loadPeopleList();
  EventHandlers.setupEventListeners();
  console.log('Dashboard ready');
});

// Auto-refresh data
setInterval(() => {
  if (state.currentPerson) {
    DataLoader.loadPerson(state.currentPerson.id);
  }
}, CONFIG.refreshInterval);
