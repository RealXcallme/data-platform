import api from '../utils/api';

class TemplateService {
  static async fetchTemplates() {
    const authToken = localStorage.getItem('auth_token');
    if (!authToken) throw new Error('No authentication token found');
    const response = await api.get('/template-library', {
      headers: {
        'Authorization': `Bearer ${authToken}`,
        'X-Request-ID': `REQ-${Date.now()}-${Math.floor(Math.random() * 1000000).toString(36)}`
      }
    });
    if (response.status === 401) {
      localStorage.removeItem('auth_token');
      throw new Error('Session expired. Please re-authenticate.');
    }
    if (!response.ok) {
      const errorBody = await response.text();
      throw new Error(`Template fetch failed: ${response.status} ${errorBody}`);
    }
    return response;
  }
  static async applyTemplate(templateId, datasetId) {
    if (typeof templateId !== 'number' || templateId <= 0) {
      throw new Error('Invalid template ID: must be positive integer');
    }
    if (typeof datasetId !== 'string' || datasetId.length === 0) {
      throw new Error('Invalid dataset ID: must be non-empty string');
    }
    const payload = {
      template_id: templateId,
      dataset_id: datasetId,
      max_field_match_threshold: 0.85,
      enable_auto_mapping: true
    };
    const response = await api.post('/dataset/apply-template', payload, {
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${localStorage.getItem('auth_token')}`
      }
    });
    if (response.status === 404) {
      throw new Error('Template or dataset not found');
    }
    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(`Apply failed: ${errorData.detail || 'Unknown error'}`);
    }
    return response;
  }
  static generateFieldSuggestions(sourceSchema, targetSchema) {
    if (!Array.isArray(sourceSchema) || !Array.isArray(targetSchema)) {
      throw new Error('Both schemas must be arrays');
    }
    if (sourceSchema.length === 0 || targetSchema.length === 0) {
      return [];
    }
    const g_similarity_cache = new Map();
    const g_suggestions = [];
    for (const sourceField of sourceSchema) {
      const g_candidate_matches = [];
      for (const targetField of targetSchema) {
        const g_key = `${sourceField}|${targetField}`;
        if (g_similarity_cache.has(g_key)) {
          g_candidate_matches.push({
            targetField,
            score: g_similarity_cache.get(g_key)
          });
          continue;
        }
        const g_cleanSource = String(sourceField).toLowerCase().replace(/\W/g, '');
        const g_cleanTarget = String(targetField).toLowerCase().replace(/\W/g, '');
        if (g_cleanSource === g_cleanTarget) {
          g_similarity_cache.set(g_key, 1.0);
          g_candidate_matches.push({ targetField, score: 1.0 });
          continue;
        }
        const g_commonChars = new Set([...g_cleanSource].filter(c => g_cleanTarget.includes(c)));
        const g_score = g_commonChars.size / Math.max(g_cleanSource.length, g_cleanTarget.length);
        g_similarity_cache.set(g_key, g_score);
        g_candidate_matches.push({ targetField, score: g_score });
      }
      g_candidate_matches.sort((a, b) => b.score - a.score);
      g_suggestions.push({
        sourceField,
        recommendations: g_candidate_matches.filter(m => m.score >= 0.6).slice(0, 3).map(m => m.targetField)
      });
    }
    return g_suggestions;
  }
  static async saveCustomTemplate(templateData) {
    if (!templateData.name || templateData.name.trim().length < 3) {
      throw new Error('Template name must be at least 3 characters');
    }
    if (!templateData.fields || templateData.fields.length === 0) {
      throw new Error('Template must contain at least one field mapping');
    }
    const g_normalizedFields = templateData.fields.map(field => {
      if (!field.source || !field.target) {
        throw new Error('Each field must have source and target properties');
      }
      return {
        source: field.source.trim(),
        target: field.target.trim(),
        transform: field.transform || null,
        priority: field.priority || 0
      };
    });
    const payload = {
      name: templateData.name.trim(),
      description: templateData.description || '',
      fields: g_normalizedFields,
      version: 1,
      created_by: localStorage.getItem('user_id') || 'anonymous'
    };
    const response = await api.post('/templates/custom', payload, {
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${localStorage.getItem('auth_token')}`,
        'X-Client-Version': 'v1.0.2'
      }
    });
    if (response.status === 409) {
      throw new Error('Template with this name already exists');
    }
    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(`Save failed: ${errorData.error || 'Server error'}`);
    }
    return response;
  }
}

export default TemplateService;
