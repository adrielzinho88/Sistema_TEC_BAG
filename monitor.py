from flask import Blueprint, render_template, jsonify, request, redirect, url_for
from flask_login import current_user, login_required
from sqlalchemy import func, desc, text
from app.models.user import db
from app.models.monitor import SlowQuery
from app.utils.timezone import agora
from datetime import timedelta

monitor_bp = Blueprint('monitor', __name__)


def _admin_required():
    if not current_user.is_authenticated or not current_user.admin:
        return redirect(url_for('login'))
    return None


# ── Página do dashboard ────────────────────────────────────────────────────────

@monitor_bp.route('/monitor')
@login_required
def dashboard():
    guard = _admin_required()
    if guard:
        return guard
    return render_template('monitor_dashboard.html', page_title='Monitoramento do Sistema')


# ── API: resumo de KPIs ────────────────────────────────────────────────────────

@monitor_bp.route('/api/monitor/stats')
@login_required
def api_stats():
    guard = _admin_required()
    if guard:
        return jsonify({'error': 'Forbidden'}), 403

    period = request.args.get('period', '1h')
    since  = _since(period)

    slow_count = SlowQuery.query.filter(SlowQuery.timestamp >= since).count()

    avg_dur = db.session.query(
        func.avg(SlowQuery.duration_ms)
    ).filter(SlowQuery.timestamp >= since).scalar() or 0

    max_dur = db.session.query(
        func.max(SlowQuery.duration_ms)
    ).filter(SlowQuery.timestamp >= since).scalar() or 0

    return jsonify({
        'period':          period,
        'total_requests':  0,
        'errors_5xx':      0,
        'errors_4xx':      0,
        'avg_duration_ms': 0,
        'max_duration_ms': 0,
        'avg_query_count': 0,
        'slow_queries':    slow_count,
        'slow_avg_ms':     round(float(avg_dur), 1),
        'slow_max_ms':     round(float(max_dur), 1),
    })


# ── API: requests recentes ─────────────────────────────────────────────────────

@monitor_bp.route('/api/monitor/requests')
@login_required
def api_requests():
    guard = _admin_required()
    if guard:
        return jsonify({'error': 'Forbidden'}), 403
    # monitor_requests foi removido; histórico por request não está mais disponível
    return jsonify([])


# ── API: slow queries recentes ─────────────────────────────────────────────────

@monitor_bp.route('/api/monitor/slow-queries')
@login_required
def api_slow_queries():
    guard = _admin_required()
    if guard:
        return jsonify({'error': 'Forbidden'}), 403

    period = request.args.get('period', '1h')
    limit  = min(int(request.args.get('limit', 50)), 200)
    since  = _since(period)

    rows = SlowQuery.query.filter(
        SlowQuery.timestamp >= since
    ).order_by(desc(SlowQuery.duration_ms)).limit(limit).all()

    return jsonify([r.to_dict() for r in rows])


# ── API: requests por minuto (série temporal) ──────────────────────────────────

@monitor_bp.route('/api/monitor/timeseries')
@login_required
def api_timeseries():
    guard = _admin_required()
    if guard:
        return jsonify({'error': 'Forbidden'}), 403

    period = request.args.get('period', '1h')
    since  = _since(period)

    # Série temporal de slow queries por minuto
    rows = db.session.execute(text("""
        SELECT
            DATE_TRUNC('minute', timestamp) AS minuto,
            COUNT(*)                         AS total,
            0                                AS erros,
            ROUND(AVG(duration_ms)::numeric, 1) AS avg_ms,
            COUNT(*)                         AS queries
        FROM monitor_slow_queries
        WHERE timestamp >= :since
        GROUP BY minuto
        ORDER BY minuto
    """), {'since': since}).fetchall()

    return jsonify([{
        'time':    str(r[0]),
        'total':   r[1],
        'erros':   r[2],
        'avg_ms':  float(r[3]) if r[3] else 0,
        'queries': r[4],
    } for r in rows])


# ── API: top endpoints mais lentos ─────────────────────────────────────────────

@monitor_bp.route('/api/monitor/top-endpoints')
@login_required
def api_top_endpoints():
    guard = _admin_required()
    if guard:
        return jsonify({'error': 'Forbidden'}), 403

    period = request.args.get('period', '1h')
    since  = _since(period)

    rows = db.session.execute(text("""
        SELECT
            path,
            COUNT(*)                              AS calls,
            ROUND(AVG(duration_ms)::numeric, 1)  AS avg_ms,
            ROUND(MAX(duration_ms)::numeric, 1)  AS max_ms,
            COUNT(*)                              AS avg_queries
        FROM monitor_slow_queries
        WHERE timestamp >= :since
        GROUP BY path
        ORDER BY avg_ms DESC
        LIMIT 20
    """), {'since': since}).fetchall()

    return jsonify([{
        'path':        r[0],
        'method':      '',
        'calls':       r[1],
        'avg_ms':      float(r[2]) if r[2] else 0,
        'max_ms':      float(r[3]) if r[3] else 0,
        'avg_queries': float(r[4]) if r[4] else 0,
    } for r in rows])


# ── API: limpar registros antigos ──────────────────────────────────────────────

@monitor_bp.route('/api/monitor/purge', methods=['DELETE'])
@login_required
def api_purge():
    guard = _admin_required()
    if guard:
        return jsonify({'error': 'Forbidden'}), 403

    days = int(request.args.get('days', 7))
    cutoff = agora() - timedelta(days=days)

    deleted_sq = SlowQuery.query.filter(SlowQuery.timestamp < cutoff).delete()
    db.session.commit()

    return jsonify({
        'deleted_slow_queries': deleted_sq,
        'cutoff': cutoff.isoformat(),
    })


# ── Helpers ────────────────────────────────────────────────────────────────────

def _since(period: str):
    """Converte string de período em datetime de corte."""
    now = agora()
    mapping = {
        '15m': timedelta(minutes=15),
        '1h':  timedelta(hours=1),
        '6h':  timedelta(hours=6),
        '24h': timedelta(hours=24),
        '7d':  timedelta(days=7),
    }
    return now - mapping.get(period, timedelta(hours=1))
