"""Connection probes for each datasource type"""

import socket
import time
import os


def _probe_postgres(ds):
    raw_pass = ds.get_password() if hasattr(ds, 'get_password') else ds.password
    try:
        import psycopg2
        start = time.time()
        conn = psycopg2.connect(
            host=ds.host, port=ds.port,
            database=ds.database, user=ds.username,
            password=raw_pass,
            connect_timeout=5,
        )
        cur = conn.cursor()
        cur.execute('SELECT 1')
        cur.close()
        conn.close()
        elapsed = (time.time() - start) * 1000
        return {'reachable': True, 'latency_ms': round(elapsed, 1), 'message': 'PostgreSQL 连接正常', 'kind': 'postgres'}
    except ImportError:
        return {'reachable': False, 'latency_ms': None, 'message': 'psycopg2 未安装（服务器缺少依赖）', 'kind': 'error'}
    except Exception as e:
        return {'reachable': False, 'latency_ms': None, 'message': f'PostgreSQL 连接失败：{e}', 'kind': 'postgres'}


def _probe_mysql(ds):
    raw_pass = ds.get_password() if hasattr(ds, 'get_password') else ds.password
    try:
        import pymysql
        start = time.time()
        conn = pymysql.connect(
            host=ds.host, port=ds.port,
            database=ds.database, user=ds.username,
            password=raw_pass,
            connect_timeout=5,
        )
        cur = conn.cursor()
        cur.execute('SELECT 1')
        cur.close()
        conn.close()
        elapsed = (time.time() - start) * 1000
        return {'reachable': True, 'latency_ms': round(elapsed, 1), 'message': 'MySQL 连接正常', 'kind': 'mysql'}
    except ImportError:
        return {'reachable': False, 'latency_ms': None, 'message': 'pymysql 未安装（服务器缺少依赖）', 'kind': 'error'}
    except Exception as e:
        return {'reachable': False, 'latency_ms': None, 'message': f'MySQL 连接失败：{e}', 'kind': 'mysql'}


def _probe_oracle(ds):
    raw_pass = ds.get_password() if hasattr(ds, 'get_password') else ds.password
    try:
        import oracledb
        start = time.time()
        dsn_str = f'{ds.host}:{ds.port}/{ds.database}' if ds.database else f'{ds.host}:{ds.port}'
        conn = oracledb.connect(
            user=ds.username,
            password=raw_pass,
            dsn=dsn_str,
        )
        cur = conn.cursor()
        cur.execute('SELECT 1 FROM DUAL')
        cur.close()
        conn.close()
        elapsed = (time.time() - start) * 1000
        return {'reachable': True, 'latency_ms': round(elapsed, 1), 'message': 'Oracle 连接正常', 'kind': 'oracle'}
    except ImportError:
        return _probe_tcp(ds, ds.port, 'Oracle 驱动未安装（oracledb），仅 TCP 探活')
    except Exception as e:
        error_msg = str(e)
        if 'ORA-' in error_msg or 'DPY-' in error_msg:
            return {'reachable': False, 'latency_ms': None, 'message': f'Oracle 连接失败：{error_msg}', 'kind': 'oracle'}
        return _probe_tcp(ds, ds.port, f'Oracle 驱动加载失败，TCP 探活结果')


def _probe_api(ds):
    try:
        import requests
        url = ds.host
        if not url.startswith('http'):
            url = f'http://{url}'
        start = time.time()
        resp = requests.get(url, timeout=10)
        elapsed = (time.time() - start) * 1000
        if 200 <= resp.status_code < 500:
            return {'reachable': True, 'latency_ms': round(elapsed, 1), 'message': f'API 可达（HTTP {resp.status_code}）', 'kind': 'api'}
        return {'reachable': False, 'latency_ms': round(elapsed, 1), 'message': f'API 返回 HTTP {resp.status_code}', 'kind': 'api'}
    except ImportError:
        return _probe_tcp(ds, ds.port or 80, 'requests 未安装，仅 TCP 探活')
    except Exception as e:
        return _probe_tcp(ds, ds.port or 80, f'API 请求失败（{e}），TCP 探活结果')


def _probe_file(ds):
    path = ds.host
    try:
        if not path:
            return {'reachable': False, 'latency_ms': None, 'message': '文件路径为空', 'kind': 'file'}
        start = time.time()
        if os.path.isdir(path):
            files = [f for f in os.listdir(path) if os.path.isfile(os.path.join(path, f))]
            elapsed = (time.time() - start) * 1000
            return {'reachable': True, 'latency_ms': round(elapsed, 1), 'message': f'目录可达，含 {len(files)} 个文件', 'kind': 'file'}
        if os.path.isfile(path):
            elapsed = (time.time() - start) * 1000
            return {'reachable': True, 'latency_ms': round(elapsed, 1), 'message': '文件存在', 'kind': 'file'}
        return {'reachable': False, 'latency_ms': None, 'message': f'路径不存在：{path}', 'kind': 'file'}
    except Exception as e:
        return {'reachable': False, 'latency_ms': None, 'message': f'文件检查失败：{e}', 'kind': 'file'}


def _probe_tcp(ds, default_port, prefix=''):
    host = ds.host
    port = ds.port or default_port
    try:
        start = time.time()
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        result = sock.connect_ex((host, port))
        sock.close()
        elapsed = (time.time() - start) * 1000
        if result == 0:
            msg = f'{prefix}端口 {host}:{port} 可达' if prefix else f'端口 {host}:{port} 可达'
            return {'reachable': True, 'latency_ms': round(elapsed, 1), 'message': msg, 'kind': 'tcp'}
        msg = f'{prefix}端口 {host}:{port} 不可达' if prefix else f'端口 {host}:{port} 不可达'
        return {'reachable': False, 'latency_ms': round(elapsed, 1), 'message': msg, 'kind': 'tcp'}
    except Exception as e:
        return {'reachable': False, 'latency_ms': None, 'message': f'TCP 探测失败：{e}', 'kind': 'tcp'}


def probe(ds):
    t = (ds.type or '').lower()
    if t in ('postgres', 'postgresql', 'pg'):
        return _probe_postgres(ds)
    if t in ('mysql',):
        return _probe_mysql(ds)
    if t in ('oracle',):
        return _probe_oracle(ds)
    if t in ('api', 'http', 'https', 'rest'):
        return _probe_api(ds)
    if t in ('excel', 'csv', 'file', 'filesystem'):
        return _probe_file(ds)
    if t in ('kafka',):
        return _probe_tcp(ds, 9092, 'TCP 探活（Kafka 协议未完整实现）：')
    if t in ('sqlserver', 'mssql'):
        return _probe_tcp(ds, 1433, 'TCP 探活（SQL Server 驱动未实现）：')
    if t in ('mongodb',):
        return _probe_tcp(ds, 27017, 'TCP 探活（MongoDB 驱动未实现）：')
    if t in ('redis',):
        return _probe_tcp(ds, 6379, 'TCP 探活（Redis 驱动未实现）：')
    if t in ('elasticsearch', 'es'):
        return _probe_tcp(ds, 9200, 'TCP 探活（Elasticsearch 驱动未实现）：')
    return _probe_tcp(ds, ds.port or 0, f'TCP 探活（未知类型 {ds.type}）：')
