from app.models.user import db
from app.utils.timezone import agora


class RequestLog(db.Model):
    """Registro de cada requisição HTTP recebida pelo sistema"""
    __tablename__ = 'monitor_requests'

    id            = db.Column(db.Integer, primary_key=True)
    timestamp     = db.Column(db.DateTime, default=agora, nullable=False, index=True)
    method        = db.Column(db.String(10), nullable=False)
    path          = db.Column(db.String(500), nullable=False)
    endpoint      = db.Column(db.String(200))
    status_code   = db.Column(db.Integer, nullable=False)
    duration_ms   = db.Column(db.Numeric(10, 2))             # tempo total do request
    query_count   = db.Column(db.Integer, default=0)         # nº de queries SQL
    query_time_ms = db.Column(db.Numeric(10, 2), default=0)  # tempo total das queries
    user_id       = db.Column(db.Integer)
    username      = db.Column(db.String(80))
    ip_address    = db.Column(db.String(45))                 # IPv4 ou IPv6
    user_agent    = db.Column(db.String(300))

    def to_dict(self):
        return {
            'id':            self.id,
            'timestamp':     self.timestamp.isoformat() if self.timestamp else None,
            'method':        self.method,
            'path':          self.path,
            'endpoint':      self.endpoint,
            'status_code':   self.status_code,
            'duration_ms':   float(self.duration_ms)   if self.duration_ms   else 0,
            'query_count':   self.query_count,
            'query_time_ms': float(self.query_time_ms) if self.query_time_ms else 0,
            'user_id':       self.user_id,
            'username':      self.username,
            'ip_address':    self.ip_address,
        }


class SlowQuery(db.Model):
    """Registro de queries SQL que ultrapassaram o limiar de tempo"""
    __tablename__ = 'monitor_slow_queries'

    id          = db.Column(db.Integer, primary_key=True)
    timestamp   = db.Column(db.DateTime, default=agora, nullable=False, index=True)
    request_id  = db.Column(db.Integer, db.ForeignKey('monitor_requests.id', ondelete='CASCADE'))
    path        = db.Column(db.String(500))
    statement   = db.Column(db.Text, nullable=False)
    duration_ms = db.Column(db.Numeric(10, 2), nullable=False)
    username    = db.Column(db.String(80))

    request = db.relationship('RequestLog', backref=db.backref('slow_queries', lazy='dynamic'))

    def to_dict(self):
        return {
            'id':          self.id,
            'timestamp':   self.timestamp.isoformat() if self.timestamp else None,
            'request_id':  self.request_id,
            'path':        self.path,
            'statement':   self.statement,
            'duration_ms': float(self.duration_ms) if self.duration_ms else 0,
            'username':    self.username,
        }
