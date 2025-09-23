import firebase_admin
from firebase_admin import credentials, messaging


class FireBase:
    _instance = None  # Class-level singleton reference

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(FireBase, cls).__new__(cls)
            cls._instance.__initialized = False
        return cls._instance

    def __init__(self):
        if self.__initialized:
            return  # Prevent re-initializing
        self.__initialized = True

        self.__cert_path = "admin-certificate.json"
        self.__title = "Deencircle"

        # Initialize Firebase only once
        if not firebase_admin._apps:
            cred = credentials.Certificate(self.__cert_path)
            firebase_admin.initialize_app(cred)

    def push_notification_to_token(self, token, msg, title=None):
        notification = messaging.Notification(
            title=title or self.__title,
            body=msg,
        )
        message = messaging.Message(notification=notification, token=token)
        return messaging.send(message)

    def push_notification_to_topic(self, topic, msg):
        notification = messaging.Notification(
            title=self.__title,
            body=msg,
        )
        message = messaging.Message(notification=notification, topic=topic)
        return messaging.send(message)
