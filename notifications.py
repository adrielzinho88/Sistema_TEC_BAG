from sqlalchemy import UniqueConstraint

from app.models.user import User, UserNotificationPreference, db
from app.utils.timezone import agora


class UserNotification(db.Model):
    __tablename__ = 'user_notifications'
    __table_args__ = (
        UniqueConstraint('user_id', 'source_type', 'source_id', name='uq_user_notification_source'),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), nullable=False, index=True)
    title = db.Column(db.String(150), nullable=False)
    message = db.Column(db.Text, nullable=False)
    url = db.Column(db.String(300), nullable=False)
    source_type = db.Column(db.String(30), nullable=False)
    source_id = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=agora, index=True)
    read_at = db.Column(db.DateTime)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'message': self.message,
            'url': self.url,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'read': self.read_at is not None
        }


def create_machine_stop_notifications(source_type, source_id, machine_label, message, url):
    recipients = (
        User.query.join(UserNotificationPreference)
        .filter(
            User.ativo.is_(True),
            UserNotificationPreference.receive_machine_stop_notifications.is_(True)
        )
        .all()
    )

    for recipient in recipients:
        db.session.add(UserNotification(
            user_id=recipient.id,
            title='Nova máquina parada',
            message=f'{machine_label}: {message}',
            url=url,
            source_type=source_type,
            source_id=source_id
        ))
