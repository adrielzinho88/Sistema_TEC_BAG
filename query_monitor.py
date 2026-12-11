"""
Middleware de monitoramento de requests HTTP e queries SQL.
Persiste métricas em monitor_requests e monitor_slow_queries (PostgreSQL).
"""
from flask import g, request
from sqlalchemy import event
from sqlalchemy.engine import Engine
from flask_login import current_user
import time
import logging

logger = logging.getLogger('monitor')

# Limiares configuráveis
SLOW_QUERY_MS      = 200   # gravar query se demorar mais que 200 ms
SLOW_REQUEST_MS    = 1000  # logar warning se request > 1 s
HIGH_QUERY_COUNT   = 30    # logar warning se > 30 queries por request

# Paths ignorados pelo monitoramento (estáticos, health checks, etc.)
_SKIP_PATHS = {'/favicon.ico', '/static', '/api/check-session'}

# ── Event listeners do SQLAlchemy (registrados uma única vez) ──────────────────
_listeners_registered = False

def _register_listeners():
    global _listeners_registered
    if _listeners_registered:
        return
    _listeners_registered = True

    @event.listens_for(Engine, "before_cursor_execute")
    def _before(conn, cursor, statement, parameters, context, executemany):
        context._q_start = time.perf_counter()

    @event.listens_for(Engine, "after_cursor_execute")
    def _after(conn, cursor, statement, parameters, context, executemany):
        if not hasattr(context, '_q_start'):
            return
        duration_ms = (time.perf_counter() - context._q_start) * 1000
        if hasattr(g, '_mon_queries'):
            g._mon_queries.append({
                'statement':   statement[:2000],   # limitar tamanho
                'duration_ms': duration_ms,
            })


# ── Classe principal 

class RequestMonitor:
    """Captura métricas de cada request e persiste no banco de dados."""

    def __init__(self, app=None):
        if app:
            self.init_app(app)

    def init_app(self, app):
        _register_listeners()

        @app.before_request
        def _start():
            # Ignorar caminhos de arquivo estático
            for skip in _SKIP_PATHS:
                if request.path.startswith(skip):
                    return
            g._mon_start      = time.perf_counter()
            g._mon_queries    = []

        @app.after_request
        def _finish(response):
            if not hasattr(g, '_mon_start'):
                return response

            duration_ms   = (time.perf_counter() - g._mon_start) * 1000
            queries       = getattr(g, '_mon_queries', [])
            query_count   = len(queries)
            query_time_ms = sum(q['duration_ms'] for q in queries)
            slow_queries  = [q for q in queries if q['duration_ms'] >= SLOW_QUERY_MS]

            # Log de console para requests lentos ou muitas queries
            if duration_ms >= SLOW_REQUEST_MS:
                logger.warning(
                    f"SLOW REQUEST [{response.status_code}] {request.method} {request.path} "
                    f"— {duration_ms:.0f} ms | {query_count} queries"
                )
            elif query_count >= HIGH_QUERY_COUNT:
                logger.warning(
                    f"HIGH QUERY COUNT [{response.status_code}] {request.method} {request.path} "
                    f"— {query_count} queries | {query_time_ms:.0f} ms"
                )

            # Persistência: apenas queries lentas (monitor_requests não é mais populado)
            if slow_queries:
                try:
                    from app.models.monitor import SlowQuery
                    from app.models.user import db

                    username = current_user.username if current_user.is_authenticated else None

                    for q in slow_queries:
                        db.session.add(SlowQuery(
                            path        = request.path[:500],
                            statement   = q['statement'],
                            duration_ms = round(q['duration_ms'], 2),
                            username    = username,
                        ))

                    db.session.commit()

                except Exception as exc:  # nunca deixar falha de monitoramento derrubar o response
                    logger.debug(f"monitor persist error: {exc}")
                    try:
                        from app.models.user import db
                        db.session.rollback()
                    except Exception:
                        pass

            return response


def setup_monitoring(app):
    """Inicializa o monitoramento na aplicação Flask."""
    monitor = RequestMonitor(app)
    return monitor


# ── Compatibilidade com importações antigas ────────────────────────────────────
QueryMonitor = RequestMonitor

def setup_query_monitoring(app):
    return setup_monitoring(app)

