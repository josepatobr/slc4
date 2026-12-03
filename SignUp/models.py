from django.db import models


class SignUp(models.Model):
    first_name = models.CharField(max_length=30, blank=True, null=True)
    last_name = models.CharField(max_length=30, blank=True, null=True)
    email = models.EmailField(unique=True, blank=False, null=False)
    password = models.CharField(max_length=128, blank=False, null=False)
    image_perfil = models.ImageField(
        upload_to="signup/img", default="signup/img/default.jpg", blank=True, null=True
    )

    class Meta:
        verbose_name = "usuario"
        verbose_name_plural = "usuarios"

    def __str__(self):
        return f"{self.email}"


class Status_Notification(models.TextChoices):
    ATIVADA = "ativada", "Ativada"
    DESATIVADA = "desativada", "Desativada"


class Contatos(models.Model):
    first_name = models.CharField(max_length=30, default="email")
    last_name = models.CharField(max_length=30, default="none")
    email = models.EmailField()
    notification = models.CharField(
        max_length=20, choices=Status_Notification, default=Status_Notification.ATIVADA
    )
    image_perfil = models.ImageField(
        upload_to="signup/img", default="signup/img/default.jpg", blank=True, null=True
    )

    class Meta:
        verbose_name = "contato"
        verbose_name_plural = "contatos"

    def __str__(self):
        return f"Mensagem de {self.first_name} {self.last_name} - {self.email}"


class Mensagens(models.Model):
    contatos = models.ForeignKey(Contatos, on_delete=models.CASCADE)
    message = models.TextField()
    image = models.ImageField(upload_to="contatos/img", blank=True, null=True)
    video = models.FileField(upload_to="contatos/video", blank=True, null=True)
    data_envio = models.DateTimeField(auto_now_add=True, null=True)

    class Meta:
        verbose_name = "mensagem"
        verbose_name_plural = "mensagens"

    def __str__(self):
        return f"Mensagem para {self.contatos.first_name} {self.contatos.last_name}"


class Mensagem_contato_selecionado(models.Model):
    contatos = models.ForeignKey(Contatos, on_delete=models.CASCADE)
    message = models.TextField()
    image = models.ImageField(upload_to="contatos/img", blank=True, null=True)
    video = models.FileField(upload_to="contatos/video", blank=True, null=True)
    data_envio = models.DateTimeField(auto_now_add=True, null=True)

    class Meta:
        verbose_name = "mensagem"
        verbose_name_plural = "mensagens"

    def __str__(self):
        return f"Mensagem para {self.contatos.first_name} {self.contatos.last_name}"
