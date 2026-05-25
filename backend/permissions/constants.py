"""RBAC 权限常量"""

# 权限编码
DATASOURCE_VIEW   = 'datasource:view'
DATASOURCE_CREATE = 'datasource:create'
DATASOURCE_UPDATE = 'datasource:update'
DATASOURCE_DELETE = 'datasource:delete'

SYNC_VIEW    = 'sync:view'
SYNC_CREATE  = 'sync:create'
SYNC_UPDATE  = 'sync:update'
SYNC_DELETE  = 'sync:delete'
SYNC_ENABLE  = 'sync:enable'
SYNC_EXECUTE = 'sync:execute'

ETL_VIEW   = 'etl:view'
ETL_CREATE = 'etl:create'
ETL_EDIT   = 'etl:edit'
ETL_DELETE = 'etl:delete'
ETL_RUN    = 'etl:run'

EXECUTION_VIEW = 'execution:view'

RUNTIME_VIEW = 'runtime:view'

WORKSPACE_VIEW           = 'workspace:view'
WORKSPACE_CREATE         = 'workspace:create'
WORKSPACE_UPDATE         = 'workspace:update'
WORKSPACE_DELETE         = 'workspace:delete'
WORKSPACE_MANAGE_MEMBERS = 'workspace:manage_members'
WORKSPACE_COMMENT        = 'workspace:comment'
WORKSPACE_ASSIGN_TASK    = 'workspace:assign_task'
WORKSPACE_SHARE_RESOURCE = 'workspace:share_resource'

AUDIT_VIEW = 'audit:view'

# 角色-权限映射
ROLE_PERMISSIONS = {
    'admin': [
        DATASOURCE_VIEW, DATASOURCE_CREATE, DATASOURCE_UPDATE, DATASOURCE_DELETE,
        SYNC_VIEW, SYNC_CREATE, SYNC_UPDATE, SYNC_DELETE, SYNC_ENABLE, SYNC_EXECUTE,
        ETL_VIEW, ETL_CREATE, ETL_EDIT, ETL_DELETE, ETL_RUN,
        EXECUTION_VIEW,
        RUNTIME_VIEW,
        WORKSPACE_VIEW, WORKSPACE_CREATE, WORKSPACE_UPDATE, WORKSPACE_DELETE,
        WORKSPACE_MANAGE_MEMBERS, WORKSPACE_COMMENT, WORKSPACE_ASSIGN_TASK, WORKSPACE_SHARE_RESOURCE,
        AUDIT_VIEW,
    ],
    'developer': [
        DATASOURCE_VIEW, DATASOURCE_CREATE, DATASOURCE_UPDATE,
        SYNC_VIEW, SYNC_CREATE, SYNC_UPDATE, SYNC_ENABLE, SYNC_EXECUTE,
        ETL_VIEW, ETL_CREATE, ETL_EDIT, ETL_RUN,
        EXECUTION_VIEW, RUNTIME_VIEW,
        WORKSPACE_VIEW, WORKSPACE_CREATE, WORKSPACE_UPDATE,
        WORKSPACE_MANAGE_MEMBERS, WORKSPACE_COMMENT, WORKSPACE_ASSIGN_TASK, WORKSPACE_SHARE_RESOURCE,
    ],
    'viewer': [
        DATASOURCE_VIEW,
        SYNC_VIEW,
        ETL_VIEW,
        EXECUTION_VIEW,
        RUNTIME_VIEW,
        WORKSPACE_VIEW, WORKSPACE_COMMENT,
        RUNTIME_VIEW,
    ],
}
