from dateutil.utils import today

from gui.gui_pyhon.notif_gui import NotificationGui
from models.managers.notif_manager import NotificationManager
from gui.gui_pyhon.base_notification import BaseNotification
from models.settings.settings_manager import get_settings, set_settings

from database.models import Notification
from database.database import SessionLocal

from plyer import notification
from datetime import datetime
from datetime import date as d
from threading import Timer

from .signal_bus import Worker

class NotificationControl(NotificationGui, NotificationManager):
    db = SessionLocal()
    def __init__(self):
        super().__init__()

        self.worker = Worker(self.task_scheduler)
        self.worker.finished.connect(self.update_widgets)
        self.worker.start()

        self.delete_btn.clicked.connect(self.clear_notifications)

    def task_scheduler(self):
        if not self.notified_today():
            current_time = datetime.now()
            run_time = current_time.replace(hour=9, minute=0, second=0, microsecond=0)

            if run_time <= current_time:
                self.update_notifications()
            else:
                time_to_sleep = (run_time - current_time).total_seconds()
                Timer(time_to_sleep, self.task_scheduler).start()

    def notified_today(self):
        notified = get_settings("notified_on") 
        if notified:
            today_date = d.today()
            if today_date == notified:
                return True
            else:
                set_settings("notified_on", today_date)
                return False
        else:
            set_settings("notified_on", d.today())
            return False

    def update_notifications(self):
        self.check_for_notifications()
        self.update_widgets()
        self.sending_notifications()
 
    def update_widgets(self):
        self.clear_layout(self.lay)
        notifications = Notification.get_all(db=self.db)
        for notification in notifications:
            notif = BaseNotification(parent=self.notif_area, 
                        title=notification.title, message=notification.message, id=notification.id,
                                     bg=notification.bg)
            self.lay.addWidget(notif)
        self.sending_notifications()

    def clear_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(None)
                widget.deleteLater()
    
    def sending_notifications(self):
        notif_to_send = Notification.get_notif_to_send(db=self.db)
        if notif_to_send:
            self.send_email(notif_to_send)
            self.show_on_pc(notif_to_send)
            Notification.update_sent(db=self.db)

    def send_email(self, notifs):
        pass

    def show_on_pc(self, notifs):
        for notif in notifs:
            notification.notify(title=notif.title, message=notif.message, timeout=10)

    def clear_notifications(self):
        Notification.delete_all(self.db)
        self.clear_layout(self.lay)

