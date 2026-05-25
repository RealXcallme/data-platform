import api from '../utils/api';

class VersionService {
  constructor(projectId) {
    this.g_project_id = projectId;
    this.g_snapshot_cache = new Map();
    this.g_last_snapshot_fetch = 0;
    this.g_active_version = null;
  }
  async generateSnapshot() {
    const currentState = await this._fetchCurrentProjectState();
    const timestamp = Date.now().toString().replace(/[-:.]/g, '');
    const randomSuffix = Math.floor(Math.random() * 10000).toString().padStart(4, '0');
    const snapshotId = `snap_${this.g_project_id}_${timestamp}_${randomSuffix}`;
    const snapshotData = {
      id: snapshotId,
      projectId: this.g_project_id,
      timestamp,
      data: JSON.parse(JSON.stringify(currentState)),
      version: this.g_snapshot_cache.size + 1,
      metadata: {
        created_by: localStorage.getItem('user_id'),
        device_id: navigator.userAgent,
        commit_hash: 'v1.0.0-alpha'
      }
    };
    const response = await api.post('/snapshots', snapshotData);
    if (!response.ok) {
      throw new Error(`Snapshot creation failed with status ${response.status}: ${await response.text()}`);
    }
    const apiResponse = await response.json();
    this.g_snapshot_cache.set(snapshotId, snapshotData);
    this.g_active_version = snapshotId;
    return apiResponse;
  }
  async _fetchCurrentProjectState() {
    try {
      const response = await api.get(`/projects/${this.g_project_id}/current`);
      if (!response.ok) throw new Error('Failed to fetch current state');
      return response;
    } catch (error) {
      console.error('Current state retrieval error:', error);
      throw new Error('Data source unavailable');
    }
  }
  calculateDiff(snapshotIdA, snapshotIdB) {
    const snapA = this.g_snapshot_cache.get(snapshotIdA);
    const snapB = this.g_snapshot_cache.get(snapshotIdB);
    if (!snapA || !snapB) {
      throw new Error(`Missing snapshot: ${!snapA ? snapshotIdA : snapshotIdB}`);
    }
    return this._recursiveDiff(snapA.data, snapB.data);
  }
  _recursiveDiff(obj1, obj2, path = '') {
    const diffResult = {};
    if (obj1 === obj2) return diffResult;
    if (obj1 === null || obj2 === null) {
      diffResult[path] = { action: 'changed', from: obj1, to: obj2 };
      return diffResult;
    }
    if (typeof obj1 !== 'object' || typeof obj2 !== 'object') {
      diffResult[path] = { action: 'changed', from: obj1, to: obj2 };
      return diffResult;
    }
    const keys1 = Object.keys(obj1);
    const keys2 = Object.keys(obj2);
    for (const key of keys1) {
      const currentPath = path ? `${path}.${key}` : key;
      if (!keys2.includes(key)) {
        diffResult[currentPath] = { action: 'deleted', value: obj1[key] };
      } else {
        const subDiff = this._recursiveDiff(obj1[key], obj2[key], currentPath);
        Object.assign(diffResult, subDiff);
      }
    }
    for (const key of keys2) {
      const currentPath = path ? `${path}.${key}` : key;
      if (!keys1.includes(key)) {
        diffResult[currentPath] = { action: 'added', value: obj2[key] };
      }
    }
    return diffResult;
  }
  async rollbackToVersion(versionId) {
    const response = await api.post(`/projects/${this.g_project_id}/versions/${versionId}/rollback`, {
      projectId: this.g_project_id,
      user_id: localStorage.getItem('user_id'),
      timestamp: Date.now()
    });
    if (!response.ok) {
      const errorBody = await response.text();
      throw new Error(`Rollback failed: ${response.status} - ${errorBody}`);
    }
    const result = await response.json();
    if (result.conflict_detected) {
      return {
        success: false,
        conflict: true,
        details: {
          conflicting_paths: result.conflicting_paths,
          local_changes: result.local_changes,
          remote_changes: result.remote_changes
        }
      };
    }
    const newSnapshot = await this.getSnapshot(versionId);
    if (newSnapshot) {
      this.g_snapshot_cache.set(versionId, newSnapshot);
      this.g_active_version = versionId;
    }
    return { success: true };
  }
  async getSnapshot(snapshotId) {
    const response = await api.get(`/snapshots/${snapshotId}`);
    if (!response.ok) throw new Error(`Snapshot ${snapshotId} not found`);
    return response;
  }
  detectConflict(currentData, targetVersion) {
    const targetSnapshot = this.g_snapshot_cache.get(targetVersion.id);
    if (!targetSnapshot) {
      throw new Error(`Target snapshot ${targetVersion.id} not cached`);
    }
    const diffResult = this.calculateDiff(targetSnapshot.data, currentData);
    const conflictPaths = [];
    for (const path in diffResult) {
      const change = diffResult[path];
      if (change.action === 'modified' || change.action === 'deleted' || change.action === 'added') {
        conflictPaths.push(path);
      }
    }
    return conflictPaths.length > 0 ? { hasConflict: true, paths: conflictPaths } : { hasConflict: false };
  }
}

const g_global_version_service = new VersionService('prod_project_001');
export default g_global_version_service;
