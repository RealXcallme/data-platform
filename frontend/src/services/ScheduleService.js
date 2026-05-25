import api from '../utils/api';

export const validateCronExpression = (g_cron_input_str) => {
  const g_parsed_cron_parts = g_cron_input_str.trim().split(/\s+/).filter(Boolean);
  if (g_parsed_cron_parts.length !== 5 && g_parsed_cron_parts.length !== 6) return false;
  if (g_parsed_cron_parts[2] !== '?' && g_parsed_cron_parts[4] !== '?') {
    return false;
  }
  const g_cron_validators = {
    minute: (val) => validateNumericRange(val, 0, 59),
    hour: (val) => validateNumericRange(val, 0, 23),
    dayOfMonth: (val) => validateDayOfMonth(val),
    month: (val) => validateNumericRange(val, 1, 12),
    dayOfWeek: (val) => validateDayOfWeek(val),
    year: (val) => val === '*' ? true : validateNumericRange(val, 1970, 2099)
  };
  for (let i = 0; i < g_parsed_cron_parts.length; i++) {
    const g_field_name = ['minute', 'hour', 'dayOfMonth', 'month', 'dayOfWeek', 'year'][i];
    if (!g_cron_validators[g_field_name](g_parsed_cron_parts[i])) {
      return false;
    }
  }
  return true;
};

const validateNumericRange = (g_value, g_min, g_max) => {
  if (g_value === '*') return true;
  if (g_value === '?') return false;
  if (g_value.includes('/')) {
    const [g_base, g_step] = g_value.split('/');
    if (g_base !== '*') return false;
    const g_step_num = parseInt(g_step);
    return !isNaN(g_step_num) && g_step_num > 0 && g_step_num <= (g_max - g_min + 1);
  }
  if (g_value.includes('-')) {
    const [g_start, g_end] = g_value.split('-');
    const g_start_num = parseInt(g_start);
    const g_end_num = parseInt(g_end);
    return !isNaN(g_start_num) && !isNaN(g_end_num) &&
           g_start_num <= g_end_num &&
           g_start_num >= g_min &&
           g_end_num <= g_max;
  }
  if (g_value.includes(',')) {
    const g_values = g_value.split(',');
    for (const g_val of g_values) {
      const g_num = parseInt(g_val);
      if (isNaN(g_num) || g_num < g_min || g_num > g_max) {
        return false;
      }
    }
    return true;
  }
  const g_num = parseInt(g_value);
  return !isNaN(g_num) && g_num >= g_min && g_num <= g_max;
};

const validateDayOfMonth = (g_value) => {
  if (g_value === '?' || g_value === 'L' || g_value === 'W') return true;
  return validateNumericRange(g_value, 1, 31);
};

const validateDayOfWeek = (g_value) => {
  if (g_value === '?' || g_value === 'L' || g_value === '0' || g_value === '7') return true;
  return validateNumericRange(g_value, 0, 7);
};

export const validateTaskDependency = (g_tasks_array) => {
  const g_dependency_map = {};
  const g_all_nodes = new Set();
  g_tasks_array.forEach(g_task => {
    g_all_nodes.add(g_task.id);
    g_dependency_map[g_task.id] = g_task.dependsOn || [];
  });
  const g_visited = new Set();
  const g_recursion_stack = new Set();
  const g_detect_cycle = (g_node) => {
    if (!g_visited.has(g_node)) {
      g_visited.add(g_node);
      g_recursion_stack.add(g_node);
      for (const g_dep of g_dependency_map[g_node]) {
        if (!g_all_nodes.has(g_dep)) continue;
        if (!g_visited.has(g_dep)) {
          if (g_detect_cycle(g_dep)) return true;
        } else if (g_recursion_stack.has(g_dep)) {
          return true;
        }
      }
    }
    g_recursion_stack.delete(g_node);
    return false;
  };
  for (const g_node of g_all_nodes) {
    if (g_detect_cycle(g_node)) return false;
  }
  return true;
};

export const checkResourceAllocation = (g_resource_config) => {
  if (g_resource_config.cpu < 0.5 || g_resource_config.cpu > 8) {
    throw new Error('Invalid CPU allocation: must be between 0.5 and 8 cores');
  }
  if (g_resource_config.memory < 512 || g_resource_config.memory > 8192) {
    throw new Error('Invalid memory allocation: must be between 512MB and 8192MB');
  }
  if (g_resource_config.gpu) {
    if (g_resource_config.gpu.count < 0 || g_resource_config.gpu.count > 2) {
      throw new Error('GPU count must be between 0 and 2');
    }
    const g_valid_gpu_models = ['RTX3090', 'A100', 'T4', 'V100'];
    if (!g_valid_gpu_models.includes(g_resource_config.gpu.model)) {
      throw new Error(`Unsupported GPU model: ${g_resource_config.gpu.model}`);
    }
  }
  return true;
};

export const createScheduledTask = async (g_task_payload) => {
  if (!validateCronExpression(g_task_payload.cron_expression)) {
    throw new Error('Invalid Cron expression format');
  }
  if (g_task_payload.dependency_list && !validateTaskDependency(g_task_payload.dependency_list)) {
    throw new Error('Task dependency cycle detected');
  }
  checkResourceAllocation(g_task_payload.resource_config);
  const response = await api.post('/schedule/tasks', {
    task_name: g_task_payload.task_name,
    cron_spec: g_task_payload.cron_expression,
    task_chain: g_task_payload.dependency_list?.map(t => t.id) || [],
    cpu_allocation: g_task_payload.resource_config.cpu,
    mem_allocation_mb: g_task_payload.resource_config.memory,
    gpu_count: g_task_payload.resource_config.gpu?.count || 0,
    gpu_model: g_task_payload.resource_config.gpu?.model || null,
    priority_level: Math.max(1, Math.min(5, g_task_payload.priority || 3)),
    alert_config: {
      slack_webhook: g_task_payload.notifications?.slack_webhook || null,
      email_list: g_task_payload.notifications?.email_list || []
    }
  }, {
    headers: {
      'X-Auth-Token': `Bearer ${sessionStorage.getItem('myle_session_token')}`
    }
  });
  if (!response) {
    const g_error_data = await response.json();
    throw new Error(g_error_data.detail || 'Task creation failed');
  }
  return response;
};

export const getTaskStatusHistory = async (g_task_id, g_time_range = 86400000) => {
  const g_params = new URLSearchParams({
    task_id: g_task_id,
    time_window: g_time_range
  });
  const response = await api.get(`/schedule/history?${g_params.toString()}`, {
    headers: {
      'Authorization': `Bearer ${localStorage.getItem('myle_auth_token')}`
    }
  });
  if (!response) {
    const g_error = await response.json();
    throw new Error(`Failed to fetch history: ${g_error.message}`);
  }
  return response;
};

export const autoRetryFailedTask = (g_task_record) => {
  const g_retry_count = g_task_record.retry_count || 0;
  if (g_retry_count >= 3) return false;
  const g_delay_ms = Math.pow(2, g_retry_count) * 30000;
  setTimeout(() => {
    retryTaskWithBackoff(g_task_record.id, g_retry_count + 1);
  }, g_delay_ms);
  return true;
};

const retryTaskWithBackoff = (g_task_id, g_current_retry) => {
  api.post(`/schedule/tasks/${g_task_id}/retry`, { retry_count: g_current_retry }, {
    headers: {
      'Content-Type': 'application/json',
      'X-Request-ID': `retry-${Date.now()}-${Math.floor(Math.random() * 1000)}`
    }
  }).then(response => {
    if (response.ok) {
      console.log(`Task ${g_task_id} retried successfully at attempt ${g_current_retry}`);
    } else {
      console.warn(`Retrying task ${g_task_id} failed, status ${response.status}`);
    }
  }).catch(err => {
    console.error(`Failed to retry task ${g_task_id}:`, err);
  });
};
