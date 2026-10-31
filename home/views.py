from django.shortcuts import render, redirect
from SignUp.models import SignUp, Contatos, Mensagens
from django.shortcuts import get_object_or_404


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

def enviar_mensagem(request, contato_id):
    contato_selecionado = get_object_or_404(Contatos, id=contato_id)
    
    if request.method == 'POST':
        conteudo_mensagem = request.POST.get('conteudo')
        if conteudo_mensagem:
            try:
                mensagem = Mensagens(
                    contatos=contato_selecionado,
                    message=conteudo_mensagem
                    
                    
                    )
                mensagem.save()
            except Exception as e:
                print(f"Erro ao enviar a mensagem: {e}")
                return redirect('carregar_mensagens_ajax', contato_id=contato_id)

    return redirect('carregar_mensagens_ajax', contato_id=contato_id)

def cadastrar_contato(request):
    if request.method == 'POST':
        try:
            first_name = request.POST.get('first_name')
            last_name = request.POST.get('last_name')
            email = request.POST.get('email')
            
            if not email.exists():
                return render(request, 'cadastrar_contato.html', {'error': 'usuario não encontrado'})
            
            contato = Contatos(first_name=first_name, last_name=last_name, email=email)
            contato.save()
            return redirect('home') 
        except Exception as e:
            print(f"Erro ao cadastrar contato: {e}")
    

    return render(request, 'cadastrar_contato.html')