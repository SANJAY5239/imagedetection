from django.contrib import admin
from django.urls import path
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path("", views.home, name="home"),

    path("home/", views.home, name="home"),
    path("result/<int:id>/", views.result, name="result"),
    path("history/", views.history, name="history"),
    path("delete/<int:id>/", views.delete_record, name="delete_record"),
    path("export_csv/", views.export_csv, name="export_csv"),
    path("chatbot/", views.chatbot, name="chatbot"),
]