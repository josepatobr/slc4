from django.urls import path

from . import views

urlpatterns = [
    path("home/", views.home, name="home"),
    path(
        "carregar_mensagens/<int:contato_id>/",
        views.carregar_mensagens_ajax,
        name="carregar_mensagens_ajax",
    ),
    path("cadastrar_contato/", views.cadastrar_contato, name="cadastrar_contato"),
    path(
        "enviar_mensagem/<int:contato_selecionado_id>/",
        views.enviar_mensagem,
        name="enviar_mensagem",
    ),
    path(
        "notification/<int:contato_selecionado_id>/",
        views.notification,
        name="notification",
    ),
    path("clear_msg/<int:contato_selecionado_id>/", views.clear_msg, name="clear_msg"),
    path(
        "msg_recebida/<int:contato_selecionado_id>/",
        views.mensagem_recebida,
        name="mensagem_recebida",
    ),
]
