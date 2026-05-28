from django.db import models


class Workspace(models.Model):
    name = models.CharField(max_length=128, verbose_name='空间名称')
    description = models.TextField(blank=True, default='', verbose_name='描述')
    status = models.CharField(max_length=16, default='active', choices=[('active','活跃'),('archived','已归档')], verbose_name='状态')
    created_by = models.CharField(max_length=64, default='admin', verbose_name='创建者')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'workspaces'
        ordering = ['-updated_at']
        verbose_name = '工作空间'
        verbose_name_plural = '工作空间'

    def to_dict(self, include_counts=False):
        data = {
            'id': self.id, 'name': self.name, 'description': self.description,
            'status': self.status, 'created_by': self.created_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_counts:
            data['member_count'] = self.members.count()
            data['announcement_count'] = self.announcements.count()
        return data


class WorkspaceMember(models.Model):
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name='members', verbose_name='所属空间')
    username = models.CharField(max_length=64, verbose_name='用户名')
    role = models.CharField(max_length=16, default='member', choices=[('owner','拥有者'),('admin','管理员'),('member','成员'),('viewer','观察者')], verbose_name='角色')
    joined_at = models.DateTimeField(auto_now_add=True, verbose_name='加入时间')

    class Meta:
        db_table = 'workspace_members'
        unique_together = [('workspace', 'username')]
        verbose_name = '空间成员'
        verbose_name_plural = '空间成员'

    def to_dict(self):
        return {'id': self.id, 'workspace_id': self.workspace_id, 'username': self.username, 'role': self.role, 'joined_at': self.joined_at.isoformat() if self.joined_at else None}


class Announcement(models.Model):
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name='announcements', verbose_name='所属空间')
    title = models.CharField(max_length=256, verbose_name='标题')
    content = models.TextField(blank=True, default='', verbose_name='内容')
    author = models.CharField(max_length=64, verbose_name='发布者')
    pinned = models.BooleanField(default=False, verbose_name='置顶')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='发布时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='编辑时间')

    class Meta:
        db_table = 'workspace_announcements'
        ordering = ['-pinned', '-created_at']
        verbose_name = '公告'
        verbose_name_plural = '公告'

    def to_dict(self):
        return {
            'id': self.id, 'workspace_id': self.workspace_id,
            'title': self.title, 'content': self.content, 'author': self.author,
            'pinned': self.pinned,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }


class Comment(models.Model):
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name='comments', verbose_name='所属空间')
    resource_type = models.CharField(max_length=32, verbose_name='资源类型')
    resource_id = models.IntegerField(verbose_name='资源ID')
    content = models.TextField(verbose_name='内容')
    author = models.CharField(max_length=64, verbose_name='评论者')
    parent_id = models.IntegerField(null=True, blank=True, verbose_name='父评论ID')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='评论时间')

    class Meta:
        db_table = 'workspace_comments'
        ordering = ['-created_at']
        verbose_name = '评论'
        verbose_name_plural = '评论'

    def to_dict(self):
        return {
            'id': self.id, 'workspace_id': self.workspace_id,
            'resource_type': self.resource_type, 'resource_id': self.resource_id,
            'content': self.content, 'author': self.author,
            'parent_id': self.parent_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class CollaborationTask(models.Model):
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name='tasks', verbose_name='所属空间')
    title = models.CharField(max_length=256, verbose_name='标题')
    description = models.TextField(blank=True, default='', verbose_name='描述')
    assignee = models.CharField(max_length=64, blank=True, default='', verbose_name='负责人')
    status = models.CharField(max_length=16, default='todo', choices=[('todo','待办'),('doing','进行中'),('done','已完成'),('blocked','阻塞')], verbose_name='状态')
    priority = models.CharField(max_length=8, default='medium', choices=[('low','低'),('medium','中'),('high','高')], verbose_name='优先级')
    due_date = models.DateField(null=True, blank=True, verbose_name='截止日期')
    created_by = models.CharField(max_length=64, default='admin', verbose_name='创建者')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'workspace_tasks'
        ordering = ['-updated_at']
        verbose_name = '协作任务'
        verbose_name_plural = '协作任务'

    def to_dict(self):
        return {
            'id': self.id, 'workspace_id': self.workspace_id,
            'title': self.title, 'description': self.description,
            'assignee': self.assignee, 'status': self.status,
            'priority': self.priority, 'due_date': self.due_date.isoformat() if self.due_date else None,
            'created_by': self.created_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }


class SharedResource(models.Model):
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name='resources', verbose_name='所属空间')
    resource_type = models.CharField(max_length=32, verbose_name='资源类型')
    resource_id = models.IntegerField(verbose_name='资源ID')
    resource_name = models.CharField(max_length=256, verbose_name='资源名称')
    shared_by = models.CharField(max_length=64, verbose_name='分享者')
    shared_at = models.DateTimeField(auto_now_add=True, verbose_name='分享时间')

    class Meta:
        db_table = 'workspace_resources'
        ordering = ['-shared_at']
        verbose_name = '共享资源'
        verbose_name_plural = '共享资源'

    def to_dict(self):
        return {
            'id': self.id, 'workspace_id': self.workspace_id,
            'resource_type': self.resource_type, 'resource_id': self.resource_id,
            'resource_name': self.resource_name, 'shared_by': self.shared_by,
            'shared_at': self.shared_at.isoformat() if self.shared_at else None,
        }
