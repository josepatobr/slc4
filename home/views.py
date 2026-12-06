import base64
import json
import uuid

from django.contrib.auth.decorators import login_required
from django.core.files.base import ContentFile
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from SignUp.models import Contatos, Mensagem_contato_selecionado, Mensagens, SignUp


@login_required(login_url="/slc4/sign_up/")
def home(request):
    contatos = Contatos.objects.all()
    context = {
        "contatos": contatos,
    }
    return render(request, "home.html", context)


@login_required(login_url="/slc4/sign_up/")
def cadastrar_contato(request):
    contatos = Contatos.objects.all()
    context = {
        "contatos": contatos,
    }

    if request.method == "POST":
        try:
            first_name = request.POST.get("first_name")
            last_name = request.POST.get("last_name")
            email = (request.POST.get("email") or "").strip()

            if not email or not SignUp.objects.filter(email=email).exists():
                return render(
                    request,
                    "cadastrar_contato.html",
                    {"error": "usuario não encontrado"},
                )

            contato = Contatos(
                first_name=str(first_name), last_name=str(last_name), email=email
            )
            contato.save()
            return redirect("home")

        except (KeyError, ValueError):
            return JsonResponse("Erro ao cadastrar contato", status=500)

    return render(request, "cadastrar_contato.html", context)


def carregar_mensagens_ajax(request, contato_id):
    contato_selecionado = get_object_or_404(Contatos, id=contato_id)
    enviadas = Mensagens.objects.filter(contatos=contato_selecionado)
    recebidas = Mensagem_contato_selecionado.objects.filter(
        contatos=contato_selecionado
    ).order_by("data_envio", "id")

    itens = []

    for m in enviadas:
        itens.append(
            {
                "tipo": "enviada",
                "texto": m.message,
                "imagem_url": m.image.url if m.image else None,
                "data": m.data_envio,
            }
        )

    for m in recebidas:
        itens.append(
            {
                "tipo": "recebida",
                "texto": m.message,
                "imagem_url": m.image.url if m.image else None,
                "data": m.data_envio,
            }
        )

    itens.sort(key=lambda item: item["data"] or timezone.now())

    context = {
        "contato_selecionado": contato_selecionado,
        "mensagens": itens,
    }
    return render(request, "partials/chat_parcial.html", context)


def enviar_mensagem(request, contato_selecionado_id):
    contato_selecionado = get_object_or_404(Contatos, id=contato_selecionado_id)
    imagem_arquivo = None

    if request.method != "POST":
        return JsonResponse({"sucesso": False, "erro": "Método inválido"}, status=405)

    try:
        if request.content_type and request.content_type.startswith(
            "multipart/form-data"
        ):
            conteudo_mensagem = (request.POST.get("mensagem") or "").strip()
            imagem_arquivo = request.FILES.get("imagem")

        else:
            body_data = json.loads(request.body)
            
            conteudo_mensagem = (body_data.get("mensagem") or "").strip()
            raw_imagem = body_data.get("imagem")

        if raw_imagem:
            imagem_arquivo = _decodificar_imagem_base64(raw_imagem)

        if not conteudo_mensagem and not imagem_arquivo:
            return JsonResponse(
                {"sucesso": False, "erro": "Mensagem vazia"}, status=400
            )



        if imagem_arquivo:
            mensagem_com_img = Mensagens(
                contatos=contato_selecionado,
                message=conteudo_mensagem,
                image=imagem_arquivo,
                data_envio=timezone.now(),
            )
            mensagem_com_img.save()
            return JsonResponse(
                {
                    "sucesso": True,
                    "imagem_url": mensagem_com_img.image.url
                    if mensagem_com_img.image
                    else None,
                }
            )

        else:
            mensagem_sem_imagem = Mensagens(
                contatos=contato_selecionado,
                message=conteudo_mensagem,
                data_envio=timezone.now(),
            )
            mensagem_sem_imagem.save()
            return JsonResponse(
                {
                    "sucesso": True,
                    "mensagem_info": "mensagem veio sem imagem",
                    "imagem_url": None,
                },
                status=200,
            )

    except json.JSONDecodeError:
        return JsonResponse({"sucesso": False, "erro": "JSON inválido"}, status=400)
    except (KeyError, ValueError):
        return JsonResponse({"sucesso": False, "erro": "dados invalidos"}, status=500)


def _decodificar_imagem_base64(raw_imagem):
    if not raw_imagem or not isinstance(raw_imagem, str):
        return None

    ext = "png"
    base64_str = raw_imagem
    if ";base64," in raw_imagem:
        cabecalho, base64_str = raw_imagem.split(";base64,", 1)
        if "/" in cabecalho:
            candidato = cabecalho.split("/")[-1].split(";")[0].lower()
            if candidato == "jpeg":
                candidato = "jpg"
            if candidato in {"png", "jpg", "webp", "gif"}:
                ext = candidato

    return ContentFile(
        base64.b64decode(base64_str),
        name=f"{uuid.uuid4().hex}.{ext}",
    )


def mensagem_recebida(request, contato_selecionado_id):
    contato_selecionado = get_object_or_404(Contatos, id=contato_selecionado_id)

    if request.method != "POST":
        return JsonResponse({"sucesso": False, "erro": "Método inválido"}, status=405)

    try:
        body_data = json.loads(request.body)

        texto_recebido = (
            body_data.get("mensagem_contato_selecionado")
            or body_data.get("mensagem")
            or ""
        ).strip()
        raw_imagem = body_data.get("imagem")
        arquivo_imagem = _decodificar_imagem_base64(raw_imagem)

        if not texto_recebido and not arquivo_imagem:
            return JsonResponse(
                {"sucesso": False, "erro": "Mensagem vazia"}, status=400
            )

        msg = Mensagem_contato_selecionado.objects.create(
            contatos=contato_selecionado,
            message=texto_recebido,
            image=arquivo_imagem,
            data_envio=timezone.now(),
        )

        return JsonResponse(
            {
                "sucesso": True,
                "id": msg.id,
                "imagem_url": msg.image.url if msg.image else None,
            },
            status=201,
        )

    except json.JSONDecodeError:
        return JsonResponse({"sucesso": False, "erro": "JSON inválido"}, status=400)
    except (KeyError, ValueError):
        return JsonResponse({"sucesso": False, "erro": "dados invalidos"}, status=500)


def clear_msg(request, contato_selecionado_id):
    contato_selecionado = get_object_or_404(Contatos, id=contato_selecionado_id)

    if request.method == "GET":
        return render(
            request,
            "partials/clear_msg.html",
            {"contato_selecionado": contato_selecionado},
        )

    if request.method == "POST":
        try:
            body_data = json.loads(request.body)
            confirmacao = body_data.get("delete_confirmado")
            if confirmacao == "sim":
                Mensagens.objects.filter(contatos=contato_selecionado).delete()
                Mensagem_contato_selecionado.objects.filter(
                    contatos=contato_selecionado
                ).delete()
                return JsonResponse({"sucesso": True, "apagado": True})

            if confirmacao == "nao":
                return JsonResponse({"sucesso": True, "apagado": False})
            return JsonResponse(
                {"sucesso": False, "erro": "Opção inválida"}, status=400
            )
        except (KeyError, ValueError):
            return JsonResponse(
                {"sucesso": False, "erro": "Dados inválidos"}, status=400
            )
    return JsonResponse({"sucesso": False, "erro": "Método inválido"}, status=405)


def notification(request, contato_selecionado_id):
    contato_selecionado = get_object_or_404(Contatos, id=contato_selecionado_id)

    if request.method == "POST":
        try:
            body_data = json.loads(request.body)
            novo_status = body_data.get("notification")
        except json.JSONDecodeError:
            novo_status = None

        if novo_status == "ativada":
            contato_selecionado.notification = "ativada"
        elif novo_status == "desativada":
            contato_selecionado.notification = "desativada"
        else:
            return JsonResponse(
                {"sucesso": False, "erro": "Status inválido"}, status=400
            )

        contato_selecionado.save()

        return JsonResponse({"sucesso": True}, status=200)

    context = {
        "contato_selecionado": contato_selecionado,
    }

    return render(request, "partials/notification.html", context)
