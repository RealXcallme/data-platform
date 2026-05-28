const env = process.env.NODE_ENV || 'development'

const config = {
  development: {
    apiBaseUrl: '/api',
    timeout: 30000,
    mockEnabled: true
  },
  production: {
    apiBaseUrl: '/api',
    timeout: 30000,
    mockEnabled: false
  },
  staging: {
    apiBaseUrl: '/api',
    timeout: 30000,
    mockEnabled: false
  }
}

export const getConfig = () => config[env]

export const envConfig = config[env]

export const API_BASE_URL = envConfig.apiBaseUrl
export const TIMEOUT = envConfig.timeout
export const MOCK_ENABLED = envConfig.mockEnabled

export default config