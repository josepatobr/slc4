from django.shortcuts import render

def sign_up(request):
    return render(request, 'sign_up.html')

#fazer o cadastro