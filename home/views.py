from django.shortcuts import render, redirect, get_object_or_404
from SignUp.models import Contatos, Mensagens, Mensagem_contato_selecionado
import json
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.utils import timezone



@login_required(login_url="/slc4/sign_up/")
def home(request):
    contatos = Contatos.objects.all()    
    context = {
        'contatos': contatos,
    }
    return render(request, 'home.html', context)



@login_required(login_url="/slc4/sign_up/")
def cadastrar_contato(request):
    contatos = Contatos.objects.all()    
    context = {
        'contatos': contatos,
    }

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
    

    return render(request, 'cadastrar_contato.html', context)



def carregar_mensagens_ajax(request, contato_id):
    contato_selecionado = get_object_or_404(Contatos, id=contato_id)
    enviadas = Mensagens.objects.filter(contatos=contato_selecionado)
    recebidas = Mensagem_contato_selecionado.objects.filter(contatos=contato_selecionado).order_by("data_envio", "id")


    itens = []
    for m in enviadas:
        itens.append({"tipo": "enviada", "texto": m.message, "data": m.data_envio})

    for m in recebidas:
        itens.append({"tipo": "recebida", "texto": m.message, "data": m.data_envio})

    itens.sort(key=lambda item: item["data"] or timezone.now())


    context = {
        'contato_selecionado': contato_selecionado,
        'mensagens': itens,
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
                    data_envio = timezone.now()                  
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




def mensagem_recebida(request, contato_selecionado_id):
    contato_selecionado = get_object_or_404(Contatos, id=contato_selecionado_id)
    usuario = request.user

    if request.method != 'POST':
        return JsonResponse({'sucesso': False, 'erro': 'Método inválido'}, status=405)

    try:
        body_data = json.loads(request.body)
        print("--- JSON PAREADO COM SUCESSO:", body_data)

        conteudo_mensagem_recebida = (
            body_data.get("mensagem_contato_selecionado")
            or body_data.get("mensagem")
            or ""
        ).strip()        
        print(f"recebi a mensagem {conteudo_mensagem_recebida}")

        if not conteudo_mensagem_recebida:
            return JsonResponse({'sucesso': False, 'erro': 'Mensagem vazia'}, status=400)

        mensagem = Mensagem_contato_selecionado.objects.create(
            contatos=contato_selecionado,
            message=conteudo_mensagem_recebida,
            data_envio=timezone.now(),
        )
        print(f"a mensagem foi salva com sucesso: {mensagem}")
        return JsonResponse({'sucesso': True, 'id': mensagem.id}, status=201)

    except json.JSONDecodeError:
        return JsonResponse({'sucesso': False, 'erro': 'JSON inválido'}, status=400)
    except Exception as e:
        print(f"Erro ao salvar a mensagem: {e}")
        return JsonResponse({'sucesso': False, 'erro': str(e)}, status=500)




def clear_msg(request, contato_selecionado_id):
    contato_selecionado = get_object_or_404(Contatos, id=contato_selecionado_id)

    if request.method == "GET":
        return render(request, "partials/clear_msg.html", {
            "contato_selecionado": contato_selecionado
        })

    if request.method == "POST":
        try:
            body_data = json.loads(request.body)
            confirmacao = body_data.get("delete_confirmado")
            if confirmacao == "sim":
                Mensagens.objects.filter(contatos=contato_selecionado).delete()
                Mensagem_contato_selecionado.objects.filter(contatos=contato_selecionado).delete()
                return JsonResponse({"sucesso": True, "apagado": True})

            if confirmacao == "nao":
                return JsonResponse({"sucesso": True, "apagado": False})
            return JsonResponse({"sucesso": False, "erro": "Opção inválida"}, status=400)
        except Exception as e:
            return JsonResponse({"sucesso": False, "erro": str(e)}, status=400)
    return JsonResponse({"sucesso": False, "erro": "Método inválido"}, status=405)



def notification(request, contato_selecionado_id):
    contato_selecionado = get_object_or_404(Contatos, id=contato_selecionado_id)
   
    if request.method == "POST":
        try:
            body_data = json.loads(request.body)
            novo_status = body_data.get('notification')
        except json.JSONDecodeError:
            novo_status = None

        print("VALOR RECEBIDO NO POST:", novo_status)
        if novo_status == "ativada":
            contato_selecionado.notification = "ativada"
        elif novo_status == "desativada":
            contato_selecionado.notification = "desativada"
        else:
            return JsonResponse({"sucesso": False, "erro": "Status inválido"}, status=400)
        
        contato_selecionado.save()

        return JsonResponse({"sucesso": True})

    context = {
        'contato_selecionado': contato_selecionado,
    }
    
    return render(request, 'partials/notification.html', context)
