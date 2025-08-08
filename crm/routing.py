from django.urls import re_path
from crm import consumers

websocket_urlpatterns = [
    re_path(r'ws/live/(?P<room_name>\w+)/$', consumers.VideoChatConsumer.as_asgi()),
]
