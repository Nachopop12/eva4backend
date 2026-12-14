from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.views.decorators.http import require_POST
from .models import Auto, Compra
from .forms import AutoForm, RegistroClienteForm
from django.db.models import ProtectedError

# Create your views here.
@login_required
def inicio(request):
    return render(request, 'paginas/inicio.html')

def nosotros(request):
    return render(request,'paginas/nosotros.html')

def autos(request):
    autos = Auto.objects.all()
    return render(request,'autos/index.html',{'autos':autos})

def crear(request):
    formulario = AutoForm(request.POST or None, request.FILES or None)
    if formulario.is_valid():
        formulario.save()
        return redirect('autos')
    return render(request,'autos/crear.html',{'formulario':formulario})

def editar(request, id):
    auto = Auto.objects.get(id=id)
    formulario = AutoForm(request.POST or None, request.FILES or None, instance = auto)
    if formulario.is_valid() and request.POST:
        formulario.save()
        return redirect('autos')
    return render( request,'autos/editar.html',{'formulario':formulario})

def eliminar(request, id):
    auto = get_object_or_404(Auto, id=id)
    try:
        auto.delete()
    except ProtectedError:
        messages.error(request, "No se puede eliminar un vehículo que ya tiene compras registradas.")
    return redirect('autos') 

def registro(request):
    if request.user.is_authenticated:
        return redirect('autos')
    formulario = RegistroClienteForm(request.POST or None)
    if formulario.is_valid():
        formulario.save()
        return redirect('login')
    return render(request, 'registration/registro.html', {'formulario': formulario})

@login_required
@require_POST
def comprar(request, id):
    cliente = getattr(request.user, 'cliente', None)
    if cliente is None:
        messages.error(request, "Solo las cuentas de cliente pueden comprar vehículos.")
        return redirect('autos')

    compra = registrar_compra(cliente, id)
    if compra is None:
        messages.error(request, "Este vehículo ya no está disponible.")
        return redirect('autos')
    messages.success(request, f"Compraste el {compra.auto.marca} {compra.auto.modelo}.")
    return redirect('mis_compras')


@transaction.atomic
def registrar_compra(cliente, auto_id):
    auto = get_object_or_404(Auto.objects.select_for_update(), pk=auto_id)
    if not auto.disponible:
        return None
    compra = Compra.objects.create(cliente=cliente, auto=auto, precio_final=auto.precio)
    auto.disponible = False
    auto.save(update_fields=['disponible'])
    return compra


@login_required
def mis_compras(request):
    cliente = getattr(request.user, 'cliente', None)
    compras = Compra.objects.filter(cliente=cliente).select_related('auto') if cliente else []
    return render(request, 'compras/mis_compras.html', {'compras': compras})
