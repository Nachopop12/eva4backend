from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Auto, Cliente

class AutoForm(forms.ModelForm):
    class Meta:
        model = Auto
        fields = '__all__'


class RegistroClienteForm(UserCreationForm):
    first_name = forms.CharField(max_length=50, label="Nombre")
    last_name = forms.CharField(max_length=50, label="Apellido")
    email = forms.EmailField(label="Correo")
    rut = forms.CharField(max_length=12, label="RUT")
    telefono = forms.CharField(max_length=15, label="Teléfono")
    direccion = forms.CharField(max_length=120, label="Dirección")

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email")

    def clean_rut(self):
        rut = self.cleaned_data["rut"].strip()
        if Cliente.objects.filter(rut=rut).exists():
            raise forms.ValidationError("Este RUT ya está registrado.")
        return rut

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            Cliente.objects.create(
                user=user,
                rut=self.cleaned_data["rut"],
                telefono=self.cleaned_data["telefono"],
                direccion=self.cleaned_data["direccion"],
            )
        return user