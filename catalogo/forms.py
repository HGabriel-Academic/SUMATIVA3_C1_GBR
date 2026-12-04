from django import forms
from .models import Reserva
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

User = get_user_model()

class RegistroForm(UserCreationForm):
    first_name = forms.CharField(label="Nombre", max_length=150)
    email = forms.EmailField(label="Correo")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "Ya existe una cuenta con este correo."
            )
        return email

class ReservaForm(forms.ModelForm):
    class Meta:
        model = Reserva
        fields = ["nombre", "correo", "rut", "cantidad"]
        widgets = {
            "cantidad": forms.NumberInput(attrs={"min": 1, "max": 3}),
            "rut": forms.TextInput(
                attrs={"placeholder": "12.345.678-5"}
            ),
}
        
    def clean_rut(self):
        return self.cleaned_data["rut"].strip().upper()

    def clean_nombre(self):
        nombre = self.cleaned_data["nombre"].strip()
        if not nombre:
            raise forms.ValidationError("Ingresa tu nombre.")
        return nombre