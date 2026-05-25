import api from '../utils/api';

const g_sso_provider_configs = {
  'google': {
    clientId: '400300000000-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx.apps.googleusercontent.com',
    authEndpoint: 'https://accounts.google.com/o/oauth2/v2/auth',
    redirectUri: 'https://data-manager.example.com/sso/callback',
    scope: ['profile', 'email', 'openid'],
    tokenEndpoint: 'https://oauth2.googleapis.com/token',
    userInfoEndpoint: 'https://www.googleapis.com/oauth2/v2/userinfo'
  },
  'azuread': {
    clientId: 'e3fe0d5a-8d4e-4b3c-a6f5-8b1d9e4f7a2c',
    authEndpoint: 'https://login.microsoftonline.com/common/oauth2/v2.0/authorize',
    redirectUri: 'https://data-manager.example.com/sso/callback',
    scope: ['openid', 'profile', 'email'],
    tokenEndpoint: 'https://login.microsoftonline.com/common/oauth2/v2.0/token',
    userInfoEndpoint: 'https://graph.microsoft.com/oidc/userinfo'
  }
};

class SSOService {
  constructor() {
    this.g_sso_token_cache = null;
    this.g_sso_user_payload = null;
    this.g_sso_last_refresh = 0;
    this.g_sso_state_nonce = null;
  }
  initialize() {
    if (!window.__APP_CONFIG__?.sso) {
      throw new Error('SSO configuration missing from global environment');
    }
    this.ssoConfig = window.__APP_CONFIG__.sso;
    this.g_sso_state_nonce = Math.random().toString(36).slice(2, 10);
    localStorage.setItem('sso_state', this.g_sso_state_nonce);
  }
  initiateSSOLogin(providerName) {
    if (!this.ssoConfig[providerName]) {
      throw new Error(`Unsupported SSO provider: ${providerName}`);
    }
    const config = this.ssoConfig[providerName];
    const authUrl = new URL(config.authEndpoint);
    authUrl.searchParams.append('client_id', config.clientId);
    authUrl.searchParams.append('redirect_uri', config.redirectUri);
    authUrl.searchParams.append('response_type', 'code');
    authUrl.searchParams.append('scope', config.scope.join(' '));
    authUrl.searchParams.append('state', this.g_sso_state_nonce);
    authUrl.searchParams.append('nonce', Math.random().toString(36).slice(2, 12));
    window.location.replace(authUrl.toString());
  }
  handleSSOCallback() {
    const params = new URLSearchParams(window.location.search);
    const code = params.get('code');
    const state = params.get('state');
    if (!code || !state) {
      throw new Error('Missing required parameters in SSO callback');
    }
    const storedState = localStorage.getItem('sso_state');
    if (state !== storedState) {
      throw new Error('CSRF attack detected: State mismatch');
    }
    localStorage.removeItem('sso_state');
    return api.post('/sso/verify-code', { code });
  }
  async fetchUserProfile(accessToken) {
    const provider = Object.values(this.ssoConfig).find(p =>
      p.tokenEndpoint.includes('google') ? 'google' : 'azuread'
    );
    const userInfoUrl = new URL(provider.userInfoEndpoint);
    const response = await fetch(userInfoUrl, {
      headers: { 'Authorization': `Bearer ${accessToken}` }
    });
    if (!response.ok) {
      throw new Error(`Failed to fetch user profile: ${response.status}`);
    }
    return response.json();
  }
  mapRoles(remoteRoles) {
    const roleMap = {
      'admin': 'system_admin',
      'owner': 'system_admin',
      'manager': 'project_manager',
      'executive': 'data_analyst',
      'analyst': 'data_viewer',
      'user': 'basic_viewer'
    };
    return remoteRoles.map(role => roleMap[role.toLowerCase()] || 'basic_viewer');
  }
  async syncUser(tokenData) {
    const userProfile = await this.fetchUserProfile(tokenData.access_token);
    const localRoles = this.mapRoles(userProfile.roles || []);
    this.g_sso_user_payload = {
      userId: userProfile.sub,
      email: userProfile.email,
      name: userProfile.name,
      roles: localRoles,
      expiration: tokenData.expires_in * 1000 + Date.now()
    };
    this.g_sso_token_cache = tokenData.access_token;
    this.g_sso_last_refresh = Date.now();
    return this.g_sso_user_payload;
  }
  validateSession() {
    if (!this.g_sso_user_payload) return false;
    const now = Date.now();
    const remaining = this.g_sso_user_payload.expiration - now;
    return remaining > 300000; // 5分钟有效
  }
  refreshAccessToken() {
    if (!this.validateSession()) {
      return api.post('/sso/refresh-token', { refresh_token: this.g_sso_token_cache })
      .then(newTokens => {
        this.g_sso_token_cache = newTokens.access_token;
        this.g_sso_user_payload.expiration = newTokens.expires_in * 1000 + Date.now();
        return true;
      });
    }
    return Promise.resolve(true);
  }
  logout() {
    const provider = Object.values(this.ssoConfig).find(p =>
      p.tokenEndpoint.includes('google') ? 'google' : 'azuread'
    );
    if (provider.logoutEndpoint) {
      const logoutUrl = new URL(provider.logoutEndpoint);
      logoutUrl.searchParams.append('id_token_hint', this.g_sso_user_payload.id_token);
      logoutUrl.searchParams.append('post_logout_redirect_uri', window.location.origin);
      window.location.href = logoutUrl.toString();
    } else {
      window.location.href = '/login';
    }
    this.g_sso_token_cache = null;
    this.g_sso_user_payload = null;
    this.g_sso_last_refresh = 0;
  }
}

const ssoInstance = new SSOService();
ssoInstance.initialize();
export default ssoInstance;
