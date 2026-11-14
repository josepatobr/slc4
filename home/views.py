from django.shortcuts import render, redirect
from SignUp.models import Contatos, Mensagens, Status_Notification
from django.shortcuts import get_object_or_404
from datetime import datetime
import json
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required


@login_required(login_url="/slc4/sign_up/")
def home(request):
    contatos = Contatos.objects.all()    
    context = {
        'contatos': contatos,
    }
    return render(request, 'home.html', context)



def carregar_mensagens_ajax(request, contato_id):
    contato_selecionado = get_object_or_404(Contatos, id=contato_id)
    mensagens = Mensagens.objects.filter(contatos=contato_selecionado)
    
    context = {
        'contato_selecionado': contato_selecionado,
        'mensagens': mensagens,
    }
    return render(request, 'partials/chat_parcial.html', context)


def enviar_mensagem(request, contato_selecionado_id):
    print("def enviar mensagem foi acionado ")
    contato_selecionado = get_object_or_404(Contatos, id=contato_selecionado_id)
    usuario = request.user

    if request.method == 'POST':
        print("chegou o post")
        try:
            body_data = json.loads(request.body)
            print("--- JSON PAREADO COM SUCESSO:", body_data)
            

            conteudo_mensagem = body_data.get('mensagem')
            print(f"recebi a mensagem {conteudo_mensagem}")

            if conteudo_mensagem:
                mensagem = Mensagens(
                    contatos=contato_selecionado,
                    message=conteudo_mensagem,
                    data_envio = datetime.now()                    
                )
                mensagem.save()
                print(f"a mensagem foi enviada com sucesso:{mensagem}")
                return JsonResponse({'sucesso': True})
            else:
                return JsonResponse({'sucesso': False, 'erro': 'Mensagem vazia'})

        except Exception as e:
            print(f"Erro ao enviar a mensagem: {e}")
            return JsonResponse({'sucesso': False, 'erro': str(e)})

    return JsonResponse({'sucesso': False, 'erro': 'Método inválido'})


def cadastrar_contato(request):
    if request.method == 'POST':
        try:
            first_name = request.POST.get('first_name')
            last_name = request.POST.get('last_name')
            email = request.POST.get('email')
            
            '''if not email.exists():
                return render(request, 'cadastrar_contato.html', {'error': 'usuario não encontrado'})
            '''
            contato = Contatos(
                first_name=str(first_name),
                last_name=str(last_name), 
                email=email)
            contato.save()
            return redirect('home') 
        except Exception as e:
            print(f"Erro ao cadastrar contato: {e}")
    

    return render(request, 'cadastrar_contato.html')


def clear_msg(request, contato_selecionado_id):
    return None



def notification(request, contato_selecionado_id):
    contato_selecionado = get_object_or_404(Contatos, id=contato_selecionado_id)
   
    if request.method == "POST":
        novo_status = request.POST.get('notificacao')
        print("VALOR RECEBIDO NO POST:", novo_status)

        if novo_status == Status_Notification.ATIVADA:
            contato_selecionado.notification = Status_Notification.ATIVADA
        elif novo_status == Status_Notification.DESATIVADA:
            contato_selecionado.notification = Status_Notification.DESATIVADA
        
        contato_selecionado.save()
        return redirect(carregar_mensagens_ajax)

    context = {
        'contato_selecionado': contato_selecionado,
    }
    
    return render(request, 'partials/notification.html', context)
