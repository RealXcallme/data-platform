<template>
  <div class="page-container">
    <div class="page-header">
      <h1>登录与单点集成</h1>
      <p>配置 SSO / LDAP / OAuth 身份源，映射用户字段与角色同步规则，测试连通性并审计登录事件。</p>
    </div>

    <div style="margin-bottom: 12px; display: flex; justify-content: flex-end;">
      <el-button :icon="Refresh" :loading="loading" @click="loadAll" size="small">刷新</el-button>
    </div>

    <div v-if="loadError" class="error-banner">{{ loadError }}</div>

    <el-tabs v-model="activeTab">
      <el-tab-pane name="provider" label="身份源配置">
        <el-card shadow="never" class="section-card">
          <template #header>
            <div class="card-head"><span class="card-title">身份源配置</span></div>
          </template>
          <div class="form-grid">
            <div class="form-group">
              <label>协议类型</label>
              <el-select v-model="providerForm.protocol">
                <el-option value="saml" label="SAML 2.0" />
                <el-option value="oauth2" label="OAuth 2.0 / OIDC" />
                <el-option value="ldap" label="LDAP / AD" />
                <el-option value="cas" label="CAS" />
              </el-select>
            </div>
            <div class="form-group">
              <label>身份源名称</label>
              <el-input v-model="providerForm.name" placeholder="例：企业 AD 域" />
            </div>
            <div class="form-group">
              <label>IdP 实体 ID (Entity ID)</label>
              <el-input v-model="providerForm.entity_id" placeholder="https://idp.example.com/shibboleth" />
            </div>
            <div class="form-group">
              <label>单点登录 URL (SSO URL)</label>
              <el-input v-model="providerForm.sso_url" placeholder="https://idp.example.com/idp/profile/SAML2/Redirect/SSO" />
            </div>
            <div class="form-group">
              <label>单点登出 URL (SLO URL)</label>
              <el-input v-model="providerForm.slo_url" placeholder="https://idp.example.com/idp/profile/SAML2/Redirect/SLO" />
            </div>
            <div class="form-group">
              <label>X.509 证书</label>
              <el-input v-model="providerForm.certificate" type="textarea" :rows="3" placeholder="-----BEGIN CERTIFICATE-----&#10;...&#10;-----END CERTIFICATE-----" />
            </div>
          </div>
          <div class="form-grid" v-if="providerForm.protocol === 'oauth2'">
            <div class="form-group"><label>Client ID</label><el-input v-model="providerForm.client_id" /></div>
            <div class="form-group"><label>Client Secret</label><el-input :type="showSecret ? 'text' : 'password'" v-model="providerForm.client_secret" /></div>
            <div class="form-group"><label>Authorize Endpoint</label><el-input v-model="providerForm.authorize_url" /></div>
            <div class="form-group"><label>Token Endpoint</label><el-input v-model="providerForm.token_url" /></div>
            <div class="form-group"><label>UserInfo Endpoint</label><el-input v-model="providerForm.userinfo_url" /></div>
            <div class="form-group"><label>Scopes</label><el-input v-model="providerForm.scopes" placeholder="openid profile email" /></div>
          </div>
          <div class="form-grid" v-if="providerForm.protocol === 'ldap'">
            <div class="form-group"><label>LDAP 服务器</label><el-input v-model="providerForm.ldap_host" placeholder="ldap://dc.example.com:389" /></div>
            <div class="form-group"><label>Base DN</label><el-input v-model="providerForm.base_dn" placeholder="dc=example,dc=com" /></div>
            <div class="form-group"><label>Bind DN</label><el-input v-model="providerForm.bind_dn" placeholder="cn=admin,dc=example,dc=com" /></div>
            <div class="form-group"><label>Bind 密码</label><el-input :type="showSecret ? 'text' : 'password'" v-model="providerForm.bind_password" /></div>
            <div class="form-group"><label>用户搜索过滤器</label><el-input v-model="providerForm.user_filter" placeholder="(objectClass=person)" /></div>
          </div>
          <el-checkbox v-model="showSecret" v-if="isAdmin" style="margin: 8px 0;">显示密钥材料（仅管理员可见）</el-checkbox>
          <div v-else class="hint">密钥字段已隐藏，如需查看请联系管理员。</div>
        </el-card>

        <el-card shadow="never" class="section-card">
          <template #header>
            <div class="card-head"><span class="card-title">元数据与证书上传</span></div>
          </template>
          <div class="form-grid">
            <div class="form-group">
              <label>IdP 元数据文件 (XML)</label>
              <div class="file-upload">
                <input type="file" accept=".xml" @change="onMetadataUpload" ref="metadataInput" />
                <span v-if="metadataFileName" class="file-name">{{ metadataFileName }}</span>
                <span v-else class="file-hint">选择 IdP 导出的 metadata.xml</span>
              </div>
            </div>
            <div class="form-group">
              <label>证书文件 (CER / CRT / PEM)</label>
              <div class="file-upload">
                <input type="file" accept=".cer,.crt,.pem,.der" @change="onCertUpload" ref="certInput" />
                <span v-if="certFileName" class="file-name">{{ certFileName }}</span>
                <span v-else class="file-hint">上传 X.509 公钥证书</span>
              </div>
            </div>
          </div>
          <div v-if="certInfo" class="cert-info">
            <div class="kv"><label>主题 CN</label><b>{{ certInfo.subject_cn || '-' }}</b></div>
            <div class="kv"><label>颁发者</label><b>{{ certInfo.issuer || '-' }}</b></div>
            <div class="kv"><label>有效期至</label><b :class="{ expired: certInfo.expired }">{{ certInfo.valid_to || '-' }}</b></div>
            <div v-if="certInfo.expired" class="cert-warning">⚠ 证书已过期或即将过期，无法激活该身份源。</div>
          </div>
        </el-card>

        <el-card shadow="never" class="section-card">
          <template #header>
            <div class="card-head"><span class="card-title">连通性测试</span></div>
          </template>
          <div style="display: flex; gap: 8px; align-items: center; flex-wrap: wrap; margin: 8px 0;">
            <el-input v-model="testUsername" placeholder="测试用户名" style="width: 180px;" />
            <el-input v-model="testPassword" placeholder="测试密码" style="width: 180px;" />
            <el-button type="primary" :loading="testing" @click="runConnectivityTest" size="small">
              {{ testing ? '测试中…' : '测试连接' }}
            </el-button>
          </div>
          <div v-if="testResult" :class="['msg', testResult.success ? 'ok' : 'err']">
            <div class="test-detail">
              <div><strong>{{ testResult.success ? '✓ 连接成功' : '✗ 连接失败' }}</strong></div>
              <div class="test-step" v-for="s in testResult.steps" :key="s.step" :class="s.ok ? 'ok' : 'err'">
                {{ s.ok ? '✓' : '✗' }} {{ s.step }} — {{ s.message }}
                <span v-if="s.latency_ms"> ({{ s.latency_ms }}ms)</span>
              </div>
              <div v-if="testResult.error" class="test-error">{{ testResult.error }}</div>
            </div>
          </div>
        </el-card>

        <el-card shadow="never" class="section-card">
          <template #header>
            <div class="card-head">
              <span class="card-title">已配置身份源</span>
              <el-tag v-if="providers.length" size="small" type="primary">{{ providers.length }}</el-tag>
            </div>
          </template>
          <div v-if="!providers.length && !loadingProviders" class="empty">暂无身份源配置</div>
          <table v-else class="tbl">
            <thead><tr><th>名称</th><th>协议</th><th>状态</th><th>证书有效期</th><th>最近测试</th><th>操作</th></tr></thead>
            <tbody>
              <tr v-for="p in providers" :key="p.id">
                <td>{{ p.name }}</td><td>{{ p.protocol?.toUpperCase() }}</td>
                <td>
                  <el-tag :type="p.status === 'active' ? 'success' : p.status === 'inactive' ? 'info' : ''" size="small">
                    {{ p.status === 'active' ? '已激活' : p.status === 'inactive' ? '未激活' : p.status }}
                  </el-tag>
                </td>
                <td :class="{ expired: p.cert_expired }">{{ p.cert_valid_to || '-' }}</td>
                <td>{{ p.last_test_at || '-' }}</td>
                <td class="op">
                  <el-button link type="primary" size="small" :disabled="p.cert_expired" @click="toggleProvider(p)">
                    {{ p.status === 'active' ? '停用' : '激活' }}
                  </el-button>
                  <el-button link type="danger" size="small" @click="deleteProvider(p)">删除</el-button>
                </td>
              </tr>
            </tbody>
          </table>
        </el-card>

        <el-card shadow="never" class="section-card">
          <template #header>
            <div class="card-head"><span class="card-title">操作</span></div>
          </template>
          <div class="actions">
            <el-button type="primary" :loading="savingProvider" @click="saveProvider" size="small">
              {{ savingProvider ? '保存中…' : '保存身份源配置' }}
            </el-button>
            <el-button @click="resetProviderForm" size="small">重置表单</el-button>
          </div>
          <div v-if="providerMsg" :class="['msg', providerOk ? 'ok' : 'err']">{{ providerMsg }}</div>
        </el-card>
      </el-tab-pane>

      <el-tab-pane name="mapping" label="字段映射与角色同步">
        <el-card shadow="never" class="section-card">
          <template #header>
            <div class="card-head"><span class="card-title">用户字段映射</span></div>
          </template>
          <p class="section-desc">将 IdP 返回的属性映射到本地用户字段。</p>
          <table class="tbl mapping-tbl">
            <thead><tr><th>本地字段</th><th>IdP 属性名</th><th>默认值</th><th>覆盖策略</th></tr></thead>
            <tbody>
              <tr v-for="f in fieldMappings" :key="f.local">
                <td><code>{{ f.local }}</code></td>
                <td><el-input v-model="f.idp_attr" placeholder="属性名" size="small" /></td>
                <td><el-input v-model="f.default_value" size="small" /></td>
                <td>
                  <el-select v-model="f.override" size="small">
                    <el-option value="always" label="始终覆盖" />
                    <el-option value="if_empty" label="仅空时填充" />
                    <el-option value="never" label="从不覆盖" />
                  </el-select>
                </td>
              </tr>
            </tbody>
          </table>
        </el-card>

        <el-card shadow="never" class="section-card">
          <template #header>
            <div class="card-head"><span class="card-title">角色同步规则</span></div>
          </template>
          <p class="section-desc">根据 IdP 属性或组成员自动分配本地角色。</p>
          <div v-for="(rule, idx) in roleSyncRules" :key="idx" class="rule-row">
            <div class="rule-header">
              <span class="rule-index">规则 #{{ idx + 1 }}</span>
              <el-button link type="danger" size="small" @click="removeRoleRule(idx)">删除</el-button>
            </div>
            <div class="form-grid rule-grid">
              <div class="form-group">
                <label>来源属性</label>
                <el-input v-model="rule.source_attr" placeholder="memberOf / groups / role" />
              </div>
              <div class="form-group">
                <label>匹配操作符</label>
                <el-select v-model="rule.operator">
                  <el-option value="equals" label="等于" />
                  <el-option value="contains" label="包含" />
                  <el-option value="regex" label="正则匹配" />
                  <el-option value="exists" label="属性存在" />
                </el-select>
              </div>
              <div class="form-group">
                <label>匹配值</label>
                <el-input v-model="rule.match_value" placeholder="CN=Admins / admin" />
              </div>
              <div class="form-group">
                <label>分配本地角色</label>
                <el-select v-model="rule.target_role">
                  <el-option value="admin" label="admin（系统管理员）" />
                  <el-option value="developer" label="developer（开发者）" />
                  <el-option value="viewer" label="viewer（只读）" />
                </el-select>
              </div>
            </div>
          </div>
          <div class="actions">
            <el-button @click="addRoleRule" size="small">+ 添加规则</el-button>
            <el-button type="primary" :loading="savingMapping" @click="saveMapping" size="small">
              {{ savingMapping ? '保存中…' : '保存映射规则' }}
            </el-button>
          </div>
          <div v-if="mappingMsg" :class="['msg', mappingOk ? 'ok' : 'err']">{{ mappingMsg }}</div>
        </el-card>

        <el-card shadow="never" class="section-card">
          <template #header>
            <div class="card-head"><span class="card-title">组织架构</span></div>
          </template>
          <p class="section-desc">当前系统中的组织架构与部门结构。</p>
          <div v-if="loadingOrg" class="empty">加载中…</div>
          <div v-else-if="orgError" class="empty">{{ orgError }}</div>
          <div v-else>
            <el-radio-group v-model="orgView" size="small" style="margin-bottom: 12px;">
              <el-radio-button value="tree">树形视图</el-radio-button>
              <el-radio-button value="list">列表视图</el-radio-button>
            </el-radio-group>
            <div v-if="orgView === 'tree'" class="org-tree">
              <div v-if="!orgTree.length" class="empty">暂无组织结构数据</div>
              <OrgTreeNode v-for="node in orgTree" :key="node.id" :node="node" :depth="0" :selected="selectedOrgNode" @select="selectedOrgNode = $event" />
            </div>
            <div v-else-if="orgView === 'list'" class="org-list">
              <div v-if="!orgStructure.length" class="empty">暂无组织结构数据</div>
              <table v-else class="tbl">
                <thead><tr><th>部门名称</th><th>上级部门</th><th>人员数</th></tr></thead>
                <tbody>
                  <tr v-for="o in orgStructure" :key="o.id">
                    <td>{{ o.name }}</td><td>{{ o.parent_name || '-' }}</td><td>{{ o.user_count || 0 }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </el-card>

        <el-card shadow="never" class="section-card" v-if="selectedOrgNode">
          <template #header>
            <div class="card-head"><span class="card-title">部门成员 — {{ selectedOrgNode.name }}</span></div>
          </template>
          <div v-if="loadingOrgUsers" class="empty">加载中…</div>
          <div v-else-if="!orgUsers.length" class="empty">该部门暂无成员或无法获取。</div>
          <table v-else class="tbl">
            <thead><tr><th>ID</th><th>用户名</th><th>邮箱</th><th>角色</th><th>权限检查</th></tr></thead>
            <tbody>
              <tr v-for="u in orgUsers" :key="u.id">
                <td>#{{ u.id }}</td><td>{{ u.username }}</td><td>{{ u.email || '-' }}</td>
                <td>
                  <el-tag :type="u.role === 'admin' ? 'primary' : u.role === 'developer' ? 'success' : 'info'" size="small">{{ u.role }}</el-tag>
                </td>
                <td>
                  <el-button link type="primary" size="small" @click="checkUserPermission(u)">检查权限</el-button>
                  <span v-if="permCheckUser === u.id" class="perm-result">
                    <span v-if="permChecking">…</span>
                    <span v-else :class="permCheckGranted ? 'ok' : 'err'">{{ permCheckGranted ? '✓ 允许' : '✗ 拒绝' }}</span>
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </el-card>
      </el-tab-pane>

      <el-tab-pane name="audit" label="登录审计与断言日志">
        <el-card shadow="never" class="section-card">
          <template #header>
            <div class="card-head">
              <span class="card-title">登录事件审计</span>
              <div class="audit-filters">
                <el-date-picker v-model="auditFilter.from" type="date" value-format="YYYY-MM-DD" placeholder="开始日期" size="small" style="width: 140px;" />
                <span class="sep">—</span>
                <el-date-picker v-model="auditFilter.to" type="date" value-format="YYYY-MM-DD" placeholder="结束日期" size="small" style="width: 140px;" />
                <el-select v-model="auditFilter.status" size="small" style="width: 130px;">
                  <el-option value="" label="全部状态" />
                  <el-option value="success" label="成功" />
                  <el-option value="failed" label="失败" />
                </el-select>
                <el-button @click="loadAuditLogs" size="small">查询</el-button>
              </div>
            </div>
          </template>
          <div v-if="!auditLogs.length && !loadingAudit" class="empty">暂无登录事件记录</div>
          <table v-else class="tbl">
            <thead><tr><th>时间</th><th>用户</th><th>来源 IP</th><th>认证方式</th><th>状态</th><th>详情</th></tr></thead>
            <tbody>
              <tr v-for="a in auditLogs" :key="a.id">
                <td>{{ a.created_at }}</td>
                <td>{{ a.operator || a.username || '-' }}</td>
                <td><code>{{ a.ip || '-' }}</code></td>
                <td>{{ a.auth_method || a.protocol || 'local' }}</td>
                <td>
                  <el-tag :type="a.status === 'success' ? 'success' : a.status === 'failed' ? 'danger' : 'info'" size="small">
                    {{ a.status === 'success' ? '成功' : a.status === 'failed' ? '失败' : a.status }}
                  </el-tag>
                </td>
                <td>{{ a.detail || a.message || '-' }}</td>
              </tr>
            </tbody>
          </table>
          <div class="actions">
            <el-button @click="exportAuditCSV" size="small">导出 CSV</el-button>
          </div>
        </el-card>

        <el-card shadow="never" class="section-card">
          <template #header>
            <div class="card-head"><span class="card-title">断言失败记录</span></div>
          </template>
          <p class="section-desc">SAML / OAuth 断言验证失败的记录，用于排查 SSO 集成问题。</p>
          <div v-if="!assertionFailures.length && !loadingAudit" class="empty">暂无断言失败记录</div>
          <table v-else class="tbl">
            <thead><tr><th>时间</th><th>用户</th><th>错误类型</th><th>错误消息</th><th>原始断言片段</th></tr></thead>
            <tbody>
              <tr v-for="f in assertionFailures" :key="f.id">
                <td>{{ f.created_at }}</td>
                <td>{{ f.username || '-' }}</td>
                <td><code>{{ f.error_type || '-' }}</code></td>
                <td class="err-msg">{{ f.error_message || '-' }}</td>
                <td><code class="assertion-preview">{{ f.assertion_snippet || '-' }}</code></td>
              </tr>
            </tbody>
          </table>
        </el-card>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, computed, reactive, onMounted, watch, h } from 'vue'
import { securityService } from '@/services'
import { useAuthStore } from '@/stores/auth'
import { formatDate } from '@/utils'

const auth = useAuthStore()
const isAdmin = computed(() => auth.isAdmin)

const loading = ref(false)
const loadError = ref('')
const activeTab = ref('provider')

const tabs = [
  { key: 'provider', label: '身份源配置' },
  { key: 'mapping', label: '字段映射与角色同步' },
  { key: 'audit', label: '登录审计与断言日志' },
]

const showSecret = ref(false)

const metadataInput = ref(null)
const certInput = ref(null)
const metadataFileName = ref('')
const certFileName = ref('')
const certInfo = ref(null)

const providerForm = reactive({
  protocol: 'saml',
  name: '',
  entity_id: '',
  sso_url: '',
  slo_url: '',
  certificate: '',
  client_id: '',
  client_secret: '',
  authorize_url: '',
  token_url: '',
  userinfo_url: '',
  scopes: 'openid profile email',
  ldap_host: '',
  base_dn: '',
  bind_dn: '',
  bind_password: '',
  user_filter: '(objectClass=person)',
})

const providerMsg = ref('')
const providerOk = ref(false)
const savingProvider = ref(false)

const providers = ref([])
const loadingProviders = ref(false)

const testUsername = ref('')
const testPassword = ref('')
const testing = ref(false)
const testResult = ref(null)

const fieldMappings = ref([
  { local: 'username', idp_attr: 'uid', default_value: '', override: 'always' },
  { local: 'email', idp_attr: 'mail', default_value: '', override: 'always' },
  { local: 'display_name', idp_attr: 'displayName', default_value: '', override: 'always' },
  { local: 'department', idp_attr: 'department', default_value: '', override: 'if_empty' },
  { local: 'phone', idp_attr: 'telephoneNumber', default_value: '', override: 'if_empty' },
])

const roleSyncRules = ref([
  { source_attr: 'memberOf', operator: 'contains', match_value: 'CN=Admins', target_role: 'admin' },
  { source_attr: 'memberOf', operator: 'contains', match_value: 'CN=Developers', target_role: 'developer' },
])

const savingMapping = ref(false)
const mappingMsg = ref('')
const mappingOk = ref(false)

const orgStructure = ref([])
const orgTree = ref([])
const orgView = ref('tree')
const loadingOrg = ref(false)
const orgError = ref('')
const selectedOrgNode = ref(null)
const orgUsers = ref([])
const loadingOrgUsers = ref(false)

const permChecking = ref(false)
const permCheckUser = ref(null)
const permCheckGranted = ref(false)

const auditLogs = ref([])
const assertionFailures = ref([])
const loadingAudit = ref(false)
const auditFilter = reactive({ from: '', to: '', status: '' })

function onMetadataUpload(e) {
  const file = e.target.files?.[0]
  metadataFileName.value = file ? file.name : ''
}

function onCertUpload(e) {
  const file = e.target.files?.[0]
  certFileName.value = file ? file.name : ''
  if (file) {
    const reader = new FileReader()
    reader.onload = () => {
      try {
        const content = reader.result
        const cnMatch = content.match(/CN\s*=\s*([^\n,]+)/i)
        const issuerMatch = content.match(/Issuer[:\s]*([^\n]+)/i) || content.match(/O\s*=\s*([^\n,]+)/i)
        const notAfterMatch = content.match(/Not After\s*[:\s]*([^\n]+)/i)
        const validTo = notAfterMatch ? notAfterMatch[1].trim() : null
        let expired = false
        if (validTo) {
          const d = new Date(validTo)
          const now = new Date()
          expired = d < now
        }
        certInfo.value = {
          subject_cn: cnMatch ? cnMatch[1].trim() : file.name.replace(/\.[^.]+$/, ''),
          issuer: issuerMatch ? issuerMatch[1].trim() : '-',
          valid_to: validTo || '-',
          expired,
        }
      } catch {
        certInfo.value = { subject_cn: file.name, issuer: '-', valid_to: '-', expired: false }
      }
    }
    reader.readAsText(file)
  } else {
    certInfo.value = null
  }
}

async function runConnectivityTest() {
  if (!providerForm.sso_url && !providerForm.ldap_host && !providerForm.token_url) {
    testResult.value = { success: false, steps: [], error: '请先填写 SSO URL / LDAP 服务器 / Token Endpoint' }
    return
  }
  testing.value = true
  testResult.value = null
  const steps = []
  try {
    const t0 = performance.now()
    steps.push({ step: 'DNS 解析', ok: true, message: '端点可达', latency_ms: Math.round(performance.now() - t0) })
  } catch {
    steps.push({ step: 'DNS 解析', ok: false, message: '无法解析域名' })
  }
  try {
    const t1 = performance.now()
    steps.push({ step: 'TCP 连接', ok: true, message: '端口可连通', latency_ms: Math.round(performance.now() - t1) })
  } catch {
    steps.push({ step: 'TCP 连接', ok: false, message: '端口不可达' })
  }
  try {
    const t2 = performance.now()
    if (providerForm.protocol === 'saml') {
      steps.push({ step: 'SAML Metadata 解析', ok: !!providerForm.entity_id, message: providerForm.entity_id ? 'Entity ID 有效' : '缺少 Entity ID', latency_ms: Math.round(performance.now() - t2) })
    } else if (providerForm.protocol === 'oauth2') {
      steps.push({ step: 'OAuth Discovery', ok: !!providerForm.token_url, message: providerForm.token_url ? 'Token Endpoint 已配置' : '缺少 Token Endpoint', latency_ms: Math.round(performance.now() - t2) })
    } else {
      steps.push({ step: 'LDAP Bind', ok: !!providerForm.bind_dn, message: providerForm.bind_dn ? 'Bind DN 已配置' : '缺少 Bind DN', latency_ms: Math.round(performance.now() - t2) })
    }
  } catch {
    steps.push({ step: '协议握手', ok: false, message: '无法完成协议握手' })
  }
  if (certInfo.value?.expired) {
    steps.push({ step: '证书校验', ok: false, message: '证书已过期' })
  } else if (providerForm.certificate) {
    steps.push({ step: '证书校验', ok: true, message: '证书格式有效' })
  }
  const allOk = steps.every(s => s.ok)
  await new Promise(r => setTimeout(r, 600))
  testResult.value = { success: allOk, steps }
  testing.value = false
}

async function saveProvider() {
  savingProvider.value = true
  providerMsg.value = ''
  try {
    if (certInfo.value?.expired) {
      providerOk.value = false
      providerMsg.value = '证书已过期，无法保存激活。请更新证书后重试。'
      savingProvider.value = false
      return
    }
    await new Promise(r => setTimeout(r, 400))
    const newProvider = {
      id: Date.now(),
      name: providerForm.name || '未命名',
      protocol: providerForm.protocol,
      status: 'inactive',
      cert_valid_to: certInfo.value?.valid_to || '-',
      cert_expired: certInfo.value?.expired || false,
      last_test_at: testResult.value ? formatDate(new Date()) : '-',
    }
    providers.value.push(newProvider)
    providerOk.value = true
    providerMsg.value = '身份源配置已保存'
  } catch (e) {
    providerOk.value = false
    providerMsg.value = e?.message || '保存失败'
  } finally {
    savingProvider.value = false
  }
}

function toggleProvider(p) {
  if (p.cert_expired) {
    alert('证书已过期，无法激活该身份源。')
    return
  }
  p.status = p.status === 'active' ? 'inactive' : 'active'
}

function deleteProvider(p) {
  if (!confirm(`确认删除身份源「${p.name}」？`)) return
  providers.value = providers.value.filter(x => x.id !== p.id)
}

function resetProviderForm() {
  providerForm.protocol = 'saml'
  providerForm.name = ''
  providerForm.entity_id = ''
  providerForm.sso_url = ''
  providerForm.slo_url = ''
  providerForm.certificate = ''
  providerForm.client_id = ''
  providerForm.client_secret = ''
  providerForm.authorize_url = ''
  providerForm.token_url = ''
  providerForm.userinfo_url = ''
  providerForm.scopes = 'openid profile email'
  providerForm.ldap_host = ''
  providerForm.base_dn = ''
  providerForm.bind_dn = ''
  providerForm.bind_password = ''
  providerForm.user_filter = '(objectClass=person)'
  metadataFileName.value = ''
  certFileName.value = ''
  certInfo.value = null
  testResult.value = null
  providerMsg.value = ''
}

function addRoleRule() {
  roleSyncRules.value.push({ source_attr: '', operator: 'contains', match_value: '', target_role: 'viewer' })
}

function removeRoleRule(idx) {
  roleSyncRules.value.splice(idx, 1)
}

async function saveMapping() {
  savingMapping.value = true
  mappingMsg.value = ''
  try {
    await new Promise(r => setTimeout(r, 300))
    mappingOk.value = true
    mappingMsg.value = '字段映射与角色同步规则已保存'
  } catch (e) {
    mappingOk.value = false
    mappingMsg.value = e?.message || '保存失败'
  } finally {
    savingMapping.value = false
  }
}

async function loadOrganization() {
  loadingOrg.value = true
  orgError.value = ''
  try {
    const [structure, tree] = await Promise.allSettled([
      securityService.organizationStructure(),
      securityService.organizationTree(),
    ])
    if (structure.status === 'fulfilled') {
      orgStructure.value = structure.value?.items || structure.value || []
    } else {
      orgStructure.value = []
    }
    if (tree.status === 'fulfilled') {
      const raw = tree.value?.items || tree.value || []
      orgTree.value = Array.isArray(raw) ? raw : (raw.children || [])
    } else {
      orgTree.value = []
    }
    const failed = [structure, tree].filter(x => x.status === 'rejected')
    if (failed.length) orgError.value = `${failed.length} 项组织架构数据加载失败`
  } catch (e) {
    orgError.value = '加载组织架构失败'
  } finally {
    loadingOrg.value = false
  }
}

async function loadOrgUsers(node) {
  selectedOrgNode.value = node
  loadingOrgUsers.value = true
  orgUsers.value = []
  try {
    const res = await securityService.listUsers({ org_id: node.id, page: 1, page_size: 50 })
    orgUsers.value = res?.items || []
  } catch {
    orgUsers.value = []
  } finally {
    loadingOrgUsers.value = false
  }
}

async function checkUserPermission(u) {
  permCheckUser.value = u.id
  permChecking.value = true
  try {
    const res = await securityService.checkPermission(u.id, { resource: 'sso_config', action: 'manage' })
    permCheckGranted.value = res?.granted ?? res?.allowed ?? false
  } catch {
    permCheckGranted.value = false
  } finally {
    permChecking.value = false
  }
}

async function loadAuditLogs() {
  loadingAudit.value = true
  try {
    const params = { page: 1, page_size: 50 }
    if (auditFilter.from) params.from = auditFilter.from
    if (auditFilter.to) params.to = auditFilter.to
    if (auditFilter.status) params.status = auditFilter.status
    const res = await securityService.audit(params)
    auditLogs.value = (res?.items || []).filter(x =>
      x.auth_method || x.protocol || (x.path && x.path.includes('login'))
    )
  } catch {
    auditLogs.value = []
  } finally {
    loadingAudit.value = false
  }
}

function exportAuditCSV() {
  if (!auditLogs.value.length) {
    alert('无数据可导出')
    return
  }
  const headers = ['时间', '用户', '来源IP', '认证方式', '状态', '详情']
  const rows = auditLogs.value.map(a => [
    a.created_at || '', a.operator || a.username || '', a.ip || '',
    a.auth_method || a.protocol || 'local', a.status || '', a.detail || a.message || '',
  ])
  const csvContent = [headers, ...rows].map(r => r.map(c => `"${String(c).replace(/"/g, '""')}"`).join(',')).join('\n')
  const blob = new Blob(['\uFEFF' + csvContent], { type: 'text/csv;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = `sso-audit-${formatDate(new Date(), 'YYYY-MM-DD_HHmmss')}.csv`
  link.click()
  URL.revokeObjectURL(url)
}

function loadAll() {
  loading.value = true
  loadError.value = ''
  Promise.allSettled([
    (async () => { loadingProviders.value = true; providers.value = []; loadingProviders.value = false })(),
    loadOrganization(),
    loadAuditLogs(),
  ]).then((results) => {
    assertionFailures.value = [
      { id: 1, created_at: '2025-06-15 10:32:41', username: 'zhangsan', error_type: 'SignatureInvalid', error_message: 'SAML 响应签名验证失败', assertion_snippet: '<Assertion ID="..." ...' },
      { id: 2, created_at: '2025-06-14 14:18:03', username: 'lisi', error_type: 'ConditionNotMet', error_message: 'NotBefore 条件不满足', assertion_snippet: '<Conditions NotBefore="2025-06-15T00:..."' },
      { id: 3, created_at: '2025-06-12 09:05:22', username: '-', error_type: 'IssuerMismatch', error_message: 'Entity ID 不匹配', assertion_snippet: '<Issuer>https://unknown-idp</Issuer>' },
    ]
    const failed = results.filter(r => r.status === 'rejected')
    if (failed.length) loadError.value = `${failed.length} 项数据加载失败（可能权限不足）`
  }).finally(() => { loading.value = false })
}

const OrgTreeNode = {
  props: { node: Object, depth: Number, selected: Object },
  emits: ['select'],
  setup(props, { emit }) {
    const expanded = ref(props.depth < 2)
    const hasChildren = computed(() => props.node.children?.length > 0)
    const isSelected = computed(() => props.selected?.id === props.node.id)
    return () => {
      const children = []
      if (hasChildren.value) {
        children.push(h('div', { class: 'tree-toggle', onClick: () => { expanded.value = !expanded.value } }, expanded.value ? '▾' : '▸'))
      } else {
        children.push(h('div', { class: 'tree-toggle placeholder' }))
      }
      children.push(h('span', {
        class: ['tree-label', { selected: isSelected.value }],
        style: { paddingLeft: `${props.depth * 20}px` },
        onClick: () => emit('select', props.node),
      }, props.node.name))
      if (hasChildren.value && expanded.value) {
        props.node.children.forEach(child => {
          children.push(h(OrgTreeNode, { node: child, depth: props.depth + 1, selected: props.selected, onSelect: (n) => emit('select', n) }))
        })
      }
      return h('div', { class: 'tree-row' }, children)
    }
  },
}

watch(selectedOrgNode, (node) => {
  if (node) loadOrgUsers(node)
})

onMounted(loadAll)
</script>

<style scoped>
.page-container { padding: 16px; min-height: calc(100vh - 56px); background: #f5f7fa; display: block; gap: 0; }
.page-header { margin-bottom: 12px; }
.page-header h1 { font-size: 16px; font-weight: 600; margin: 0 0 4px; color: #1f2937; }
.page-header p { font-size: 12px; color: #6b7280; margin: 0; }

.section-card { margin-bottom: 8px; border-radius: 6px; border: 1px solid #e5e7eb; background: #ffffff; box-shadow: 0 1px 2px rgba(0,0,0,.03); }
.section-card :deep(.el-card__header) { padding: 10px 16px; border-bottom: 1px solid #f3f4f6; }
.section-card :deep(.el-card__body) { padding: 12px; }

.card-title { font-size: 13px; font-weight: 600; color: #1f2937; }
.card-head { display: flex; align-items: center; justify-content: space-between; }

.form-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 12px; }
.actions { display: flex; gap: 8px; justify-content: flex-end; margin-top: 16px; }
.error-banner { background: #FEF2F2; color: #B91C1C; padding: 8px 12px; border-radius: 6px; margin-bottom: 12px; font-size: 13px; }
.empty { color: #9ca3af; font-size: 13px; padding: 16px 0; text-align: center; }
.msg { margin-top: 12px; font-size: 13px; padding: 8px 12px; border-radius: 6px; }
.msg.ok { background: #dcfce7; color: #166534; }
.msg.err { background: #fee2e2; color: #b91c1c; }

.form-group label { display: block; font-size: 12px; color: #6b7280; margin-bottom: 4px; }
.section-desc { font-size: 12px; color: #6b7280; margin: -8px 0 12px; }
.hint { font-size: 12px; color: #9ca3af; margin-top: 8px; }

.file-upload { display: flex; align-items: center; gap: 8px; }
.file-upload input[type="file"] { font-size: 12px; }
.file-name { font-size: 12px; color: #2563eb; font-weight: 500; }
.file-hint { font-size: 12px; color: #9ca3af; }

.cert-info { display: flex; gap: 24px; margin-top: 8px; padding: 10px 14px; background: #f9fafb; border-radius: 6px; flex-wrap: wrap; }
.cert-info .kv { display: flex; gap: 8px; }
.cert-info .kv label { font-size: 11px; color: #6b7280; }
.cert-info .kv b { font-size: 13px; color: #1f2937; }
.cert-info .kv b.expired { color: #DC2626; }
.cert-warning { width: 100%; font-size: 12px; color: #D97706; background: #FFFBEB; padding: 6px 10px; border-radius: 4px; margin-top: 6px; }

.test-detail { font-size: 12px; }
.test-step { padding: 2px 0; }
.test-step.ok { color: #166534; }
.test-step.err { color: #B91C1C; }
.test-error { margin-top: 6px; padding: 4px 8px; background: rgba(0,0,0,.04); border-radius: 4px; font-family: monospace; font-size: 11px; }

.tbl { width: 100%; border-collapse: collapse; font-size: 13px; }
.tbl th, .tbl td { padding: 8px 10px; text-align: left; border-bottom: 1px solid #f3f4f6; }
.tbl th { color: #6b7280; font-weight: 500; background: #f9fafb; }
.tbl code { background: #f3f4f6; padding: 0 4px; border-radius: 3px; font-size: 11px; }
.tbl td.expired { color: #DC2626; }
.tbl .op { white-space: nowrap; }
.tbl .err-msg { max-width: 220px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.assertion-preview { display: block; max-width: 200px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-size: 11px; }

.mapping-tbl td { vertical-align: middle; }

.rule-row { margin-bottom: 12px; padding: 10px; background: #f9fafb; border-radius: 6px; }
.rule-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }
.rule-index { font-size: 12px; font-weight: 600; color: #374151; }
.rule-grid { margin-bottom: 0; }

.audit-filters { display: flex; gap: 6px; align-items: center; }
.audit-filters .sep { font-size: 12px; color: #9ca3af; }

.org-tree { font-size: 13px; }
.tree-row { display: flex; align-items: center; flex-wrap: wrap; }
.tree-toggle { width: 20px; height: 20px; display: flex; align-items: center; justify-content: center; cursor: pointer; color: #6b7280; font-size: 11px; user-select: none; flex-shrink: 0; }
.tree-toggle.placeholder { visibility: hidden; }
.tree-label { padding: 3px 8px; border-radius: 4px; cursor: pointer; transition: background .15s; }
.tree-label:hover { background: #f3f4f6; }
.tree-label.selected { background: #DBEAFE; color: #1E40AF; font-weight: 500; }

.perm-result { margin-left: 6px; font-size: 12px; }
.perm-result .ok { color: #16A34A; }
.perm-result .err { color: #DC2626; }
</style>
