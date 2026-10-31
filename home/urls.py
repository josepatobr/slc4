from django.urls import path
from . import views


urlpatterns = [
    path('home/', views.home, name='home'),
    path('carregar-mensagens/<int:contato_id>/', views.carregar_mensagens_ajax, name='carregar_mensagens_ajax'),
    path('cadastrar_contato/', views.cadastrar_contato, name='cadastrar_contato'),
    path('enviar-mensagem/<int:contato_id>/', views.enviar_mensagem, name='enviar_mensagem'),
]
