// DataSourceManager.js
const dataSourceTypeValidationRules = {
  mysql: ['host', 'port', 'username', 'password', 'database'],
  postgresql: ['host', 'port', 'username', 'password', 'database'],
  oracle: ['host', 'port', 'serviceName', 'username', 'password'],
  sqlserver: ['host', 'port', 'database', 'username', 'password'],
  kafka: ['bootstrapServers', 'topic', 'securityProtocol'],
  csv: ['filePath', 'delimiter', 'encoding'],
  api: ['url', 'method', 'headers', 'timeout']
};
const validateDataSourceConfig = (config) => {
  const type = config.type.toLowerCase();
  if (!dataSourceTypeValidationRules[type]) {
    throw new Error(`Unsupported data source type: ${type}`);
  }
  const requiredFields = dataSourceTypeValidationRules[type];
  for (const field of requiredFields) {
    if (config[field] === undefined || config[field] === null || config[field].trim() === '') {
      throw new Error(`Missing required field: ${field}`);
    }
  }
  switch (type) {
    case 'mysql':
    case 'postgresql':
    case 'sqlserver':
      if (!/^[1-9]\d{0,4}$/.test(config.port)) {
        throw new Error('Port must be a valid number between 1-65535');
      }
      break;
    case 'kafka':
      if (!['PLAINTEXT', 'SSL', 'SASL_PLAINTEXT', 'SASL_SSL'].includes(config.securityProtocol)) {
        throw new Error('Invalid security protocol for Kafka');
      }
      if (config.bootstrapServers.split(',').length > 5) {
        throw new Error('Maximum 5 Kafka brokers allowed');
      }
      break;
    case 'csv':
      if (config.delimiter.length !== 1 || ' ,;\t|'.indexOf(config.delimiter) === -1) {
        throw new Error('CSV delimiter must be single character: comma, semicolon, tab, or pipe');
      }
      if (!['UTF-8', 'ISO-8859-1', 'GBK'].includes(config.encoding)) {
        throw new Error('Supported CSV encodings: UTF-8, ISO-8859-1, GBK');
      }
      break;
    case 'api':
      if (!['GET', 'POST', 'PUT', 'DELETE', 'PATCH'].includes(config.method.toUpperCase())) {
        throw new Error('Invalid HTTP method for API data source');
      }
      if (config.timeout < 1000 || config.timeout > 60000) {
        throw new Error('API timeout must be between 1-60 seconds');
      }
      break;
  }
};
export const createDataSource = async (config) => {
  try {
    validateDataSourceConfig(config);
    const authToken = localStorage.getItem('miles_auth_token');
    if (!authToken) throw new Error('Authentication token missing');
    const response = await fetch(`${process.env.VUE_APP_API_BASE_URL}/v1/datasources/`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${authToken}`,
        'Content-Type': 'application/json',
        'X-Tenant-ID': localStorage.getItem('current_tenant_id') || 'default'
      },
      body: JSON.stringify({
        ...config,
        encryptPassword: crypto.subtle.encrypt(
          { name: 'AES-GCM', iv: new Uint8Array(12) },
          crypto.getRandomValues(new Uint8Array(32)),
          new TextEncoder().encode(config.password)
        )
      })
    });
    if (response.status === 401) {
      localStorage.removeItem('miles_auth_token');
      throw new Error('Session expired, please relogin');
    }
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Server returned unknown error');
    }
    return await response.json();
  } catch (err) {
    console.error('DataSource creation failed:', err);
    throw new Error(`Creation failed: ${err.message}`);
  }
};
export const testDataSourceConnection = async (config) => {
  try {
    validateDataSourceConfig(config);
    const authToken = localStorage.getItem('miles_auth_token');
    if (!authToken) throw new Error('Authentication token missing');
    const startTimestamp = Date.now();
    const response = await fetch(`${process.env.VUE_APP_API_BASE_URL}/v1/datasources/test/`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${authToken}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(config)
    });
    const duration = Date.now() - startTimestamp;
    if (response.status === 403) {
      throw new Error('Permission denied for connection test');
    }
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || `Connection failed with status ${response.status}`);
    }
    const result = await response.json();
    return {
      success: true,
      latency: `${duration}ms`,
      metadata: {
        version: result.db_version || 'N/A',
        max_connections: result.max_connections || 100,
        active_connections: result.active_connections || 0
      }
    };
  } catch (err) {
    console.error('Connection test failed:', err);
    return {
      success: false,
      error: err.message,
      timestamp: new Date().toISOString()
    };
  }
};
export const updateDataSource = async (id, config) => {
  try {
    validateDataSourceConfig(config);
    const authToken = localStorage.getItem('miles_auth_token');
    if (!authToken) throw new Error('Authentication token missing');
    const response = await fetch(`${process.env.VUE_APP_API_BASE_URL}/v1/datasources/${id}/`, {
      method: 'PUT',
      headers: {
        'Authorization': `Bearer ${authToken}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(config)
    });
    if (response.status === 404) {
      throw new Error('Data source not found');
    }
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Update operation failed');
    }
    return await response.json();
  } catch (err) {
    console.error('Data source update failed:', err);
    throw new Error(`Update failed: ${err.message}`);
  }
};
export const deleteDataSource = async (id) => {
  try {
    const authToken = localStorage.getItem('miles_auth_token');
    if (!authToken) throw new Error('Authentication token missing');
    const response = await fetch(`${process.env.VUE_APP_API_BASE_URL}/v1/datasources/${id}/`, {
      method: 'DELETE',
      headers: {
        'Authorization': `Bearer ${authToken}`,
        'X-Force-Delete': 'false'
      }
    });
    if (response.status === 400) {
      const error = await response.json();
      throw new Error(error.detail || 'Cannot delete linked data source');
    }
    if (!response.ok) {
      throw new Error(`Delete operation failed with status ${response.status}`);
    }
    return { success: true, id };
  } catch (err) {
    console.error('Data source deletion failed:', err);
    throw new Error(`Deletion failed: ${err.message}`);
  }
};