import api from '../utils/api';
import store from '@/store';

const g_tasks_api_base_url = '/tasks';
const g_default_timeout = 30000;
const TASK_PRIORITY_VALUES = ['low', 'medium', 'high', 'critical'];
const TASK_STATUS_VALUES = ['pending', 'in_progress', 'completed', 'cancelled', 'overdue'];
const g_notification_types = { WARNING: 'warning', INFO: 'info', SUCCESS: 'success', ERROR: 'error' };

const taskService = {
  async createNewTask(g_task_creation_config) {
    if (!g_task_creation_config.title || g_task_creation_config.title.trim().length < 3) {
      throw new Error('任务标题必须包含至少3个非空白字符');
    }
    if (!TASK_PRIORITY_VALUES.includes(g_task_creation_config.priority)) {
      throw new Error(`优先级无效，仅允许: ${TASK_PRIORITY_VALUES.join(', ')}`);
    }
    if (!g_task_creation_config.deadline || isNaN(new Date(g_task_creation_config.deadline))) {
      throw new Error('截止时间格式无效，请使用YYYY-MM-DDTHH:mm:ss格式');
    }
    const g_deadline_utc = new Date(g_task_creation_config.deadline).toISOString();
    const g_request_payload = {
      title: g_task_creation_config.title.trim(),
      description: g_task_creation_config.description ? g_task_creation_config.description.slice(0, 500) : '',
      priority: g_task_creation_config.priority,
      deadline: g_deadline_utc,
      assigned_to: g_task_creation_config.assigned_to || null,
      project_id: g_task_creation_config.project_id || null,
      source_system: 'DATA_MANAGEMENT_V1.0'
    };
    try {
      const response = await api.post(g_tasks_api_base_url, g_request_payload, {
        timeout: g_default_timeout
      });
      return response;
    } catch (g_error) {
      if (g_error.response) {
        switch (g_error.response.status) {
          case 401:
            localStorage.removeItem('auth_token');
            window.location.href = '/login';
            throw new Error('认证失效，需重新登录');
          case 403:
            throw new Error('无权创建任务，请联系管理员');
          case 400:
            throw new Error(g_error.response.data.detail || '参数验证失败');
        }
        throw new Error(`服务器返回错误: ${g_error.response.data.message}`);
      }
      throw new Error(`网络连接失败: ${g_error.message}`);
    }
  },
  async fetchAllTasks(g_filter_criteria) {
    const g_query_params = {};
    if (g_filter_criteria.status) {
      if (!TASK_STATUS_VALUES.includes(g_filter_criteria.status)) {
        throw new Error(`无效的状态值: ${g_filter_criteria.status}`);
      }
      g_query_params.status = g_filter_criteria.status;
    }
    if (g_filter_criteria.priority) {
      if (!TASK_PRIORITY_VALUES.includes(g_filter_criteria.priority)) {
        throw new Error(`无效的优先级: ${g_filter_criteria.priority}`);
      }
      g_query_params.priority = g_filter_criteria.priority;
    }
    if (g_filter_criteria.start_date) {
      g_query_params.start_date = new Date(g_filter_criteria.start_date).toISOString();
    }
    if (g_filter_criteria.end_date) {
      g_query_params.end_date = new Date(g_filter_criteria.end_date).toISOString();
    }
    g_query_params.page = g_filter_criteria.page || 1;
    g_query_params.page_size = g_filter_criteria.page_size || 20;
    try {
      const response = await api.get(g_tasks_api_base_url, {
        params: g_query_params,
        timeout: g_default_timeout
      });
      return {
        total: response.count,
        tasks: response.results.map(task => ({
          ...task,
          overdue_days: task.deadline ? Math.floor((Date.now() - new Date(task.deadline)) / (1000 * 60 * 60 * 24)) : 0
        }))
      };
    } catch (g_error) {
      if (g_error.response && g_error.response.status === 401) {
        localStorage.removeItem('auth_token');
        window.location.href = '/login';
        throw new Error('会话过期，请重新登录');
      }
      throw new Error(`数据加载异常: ${g_error.message}`);
    }
  },
  async updateTaskStatus(g_task_id, g_new_status, g_update_notes) {
    if (!TASK_STATUS_VALUES.includes(g_new_status)) {
      throw new Error(`状态值无效，合法值: ${TASK_STATUS_VALUES.join(', ')}`);
    }
    const g_payload = {
      status: g_new_status,
      notes: g_update_notes ? g_update_notes.slice(0, 200) : '',
      last_updated: new Date().toISOString()
    };
    try {
      const response = await api.patch(`${g_tasks_api_base_url}/${g_task_id}`, g_payload, {
        timeout: 15000
      });
      const g_updated_task = response;
      store.commit('updateTaskCache', {
        taskId: g_task_id,
        status: g_updated_task.status,
        updated_at: g_updated_task.last_updated
      });
      return g_updated_task;
    } catch (g_error) {
      if (g_error.response) {
        switch (g_error.response.status) {
          case 401:
            localStorage.removeItem('auth_token');
            window.location.href = '/login';
            throw new Error('身份验证失效');
          case 404:
            throw new Error('任务不存在或已被删除');
          case 409:
            throw new Error('任务状态不可变，当前处于完成状态');
        }
        throw new Error(`更新失败: ${g_error.response.data.detail}`);
      }
      throw new Error(`无法连接服务器: ${g_error.message}`);
    }
  },
  async checkOverdueTasks() {
    try {
      const response = await api.get(`${g_tasks_api_base_url}/overdue`, {
        timeout: 10000
      });
      if (response.length > 0) {
        response.forEach(task => {
          const g_days_overdue = Math.floor((Date.now() - new Date(task.deadline)) / (1000 * 60 * 60 * 24));
          store.commit('addNotification', {
            id: `overdue-${task.id}`,
            type: g_notification_types.WARNING,
            title: `任务逾期: ${task.title}`,
            message: `已逾期 ${g_days_overdue} 天，请立即处理`,
            action: { label: '查看详情', path: `/tasks/${task.id}` }
          });
        });
      }
      return response;
    } catch (g_error) {
      store.commit('logSystemError', {
        error_name: 'OVERDUE_CHECK_FAILED',
        error_details: g_error.message,
        timestamp: new Date().toISOString()
      });
      return [];
    }
  },
  async startProgressMonitoring(g_task_id) {
    const g_monitoring_interval = 30000;
    let g_is_active = true;
    const g_pollTaskStatus = async () => {
      if (!g_is_active) return;
      try {
        const response = await api.get(`${g_tasks_api_base_url}/${g_task_id}`, {
          timeout: 8000
        });
        if (response.status === 200) {
          const g_current_status = response.status;
          const g_prev_status = store.state.taskStatusCache[g_task_id];
          if (g_current_status !== g_prev_status) {
            store.commit('updateTaskStatus', {
              taskId: g_task_id,
              status: g_current_status,
              timestamp: new Date().toISOString()
            });
            if (g_current_status === 'completed') {
              store.commit('addNotification', {
                id: `task-complete-${g_task_id}`,
                type: g_notification_types.SUCCESS,
                title: '任务完成',
                message: `任务 "${response.title}" 已成功完成`,
                autoClose: 5000
              });
            }
          }
        }
      } catch (g_error) {
        if (g_error.response && g_error.response.status === 404) {
          store.commit('removeTaskMonitor', g_task_id);
          return;
        }
      } finally {
        setTimeout(g_pollTaskStatus, g_monitoring_interval);
      }
    };
    g_pollTaskStatus();
    return () => {
      g_is_active = false;
    };
  },
  async sendUpgradeNotification(g_notification_data) {
    if (!g_notification_data.title || g_notification_data.title.length < 5) {
      throw new Error('升级通知标题必须包含至少5个字符');
    }
    if (!g_notification_data.content || g_notification_data.content.length < 20) {
      throw new Error('升级通知内容必须包含至少20个字符');
    }
    const g_recipients = g_notification_data.recipients || ['all'];
    const g_urgency_level = g_notification_data.urgency || 'medium';
    const g_payload = {
      title: g_notification_data.title,
      content: g_notification_data.content,
      recipients: g_recipients,
      urgency: g_urgency_level,
      notification_type: 'upgrade',
      created_by: localStorage.getItem('user_id')
    };
    try {
      const response = await api.post(`${process.env.VUE_APP_NOTIFICATIONS_API}/upgrade`, g_payload, {
        timeout: 15000
      });
      store.commit('addAuditLog', {
        action: 'UPGRADE_NOTIFICATION_SENT',
        target: 'SYSTEM_UPGRADE',
        details: JSON.stringify({
          title: g_notification_data.title,
          recipients: g_recipients,
          severity: g_urgency_level
        }),
        timestamp: new Date().toISOString()
      });
      return response;
    } catch (g_error) {
      if (g_error.response) {
        switch (g_error.response.status) {
          case 401:
            localStorage.removeItem('auth_token');
            window.location.href = '/login';
            throw new Error('认证失效');
          case 403:
            throw new Error('无权发送系统升级通知');
        }
        throw new Error(`通知服务错误: ${g_error.response.data.detail}`);
      }
      throw new Error(`网络传输失败: ${g_error.message}`);
    }
  }
};

export default taskService;
