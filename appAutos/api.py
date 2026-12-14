from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .forms import RegistroClienteForm
from .models import Auto, Compra
from .serializers import AutoSerializer, CompraSerializer
from .views import registrar_compra


@api_view(['GET', 'POST'])
def autos(request):
    if request.method == 'GET':
        serializer = AutoSerializer(Auto.objects.order_by('id'), many=True)
        return Response(serializer.data)

    serializer = AutoSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['GET', 'PUT', 'DELETE'])
@transaction.atomic
def detalle_auto(request, id):
    if request.method == 'GET':
        auto = get_object_or_404(Auto, pk=id)
        return Response(AutoSerializer(auto).data)

    auto = get_object_or_404(Auto.objects.select_for_update(), pk=id)
    if request.method == 'PUT':
        serializer = AutoSerializer(auto, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    try:
        auto.delete()
    except ProtectedError:
        return Response({'detalle': 'El auto tiene una compra registrada.'},
                        status=status.HTTP_409_CONFLICT)
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['POST'])
@permission_classes([AllowAny])
def registro(request):
    if not isinstance(request.data, dict):
        return Response({'detalle': 'Envía los campos del cliente en un objeto JSON.'},
                        status=status.HTTP_400_BAD_REQUEST)
    formulario = RegistroClienteForm(request.data)
    if not formulario.is_valid():
        return Response(formulario.errors, status=status.HTTP_400_BAD_REQUEST)
    try:
        with transaction.atomic():
            usuario = formulario.save()
    except IntegrityError:
        return Response({'detalle': 'El usuario o el RUT ya está registrado.'},
                        status=status.HTTP_400_BAD_REQUEST)
    return Response({'id': usuario.id, 'username': usuario.username},
                    status=status.HTTP_201_CREATED)


@api_view(['GET', 'POST'])
def compras(request):
    cliente = getattr(request.user, 'cliente', None)
    if request.method == 'GET':
        historial = Compra.objects.filter(cliente=cliente).order_by('id')
        return Response(CompraSerializer(historial, many=True).data)

    if cliente is None:
        return Response({'detalle': 'Solo las cuentas de cliente pueden comprar.'},
                        status=status.HTTP_403_FORBIDDEN)
    serializer = CompraSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    compra = registrar_compra(cliente, serializer.validated_data['auto'].pk)
    if compra is None:
        return Response({'detalle': 'Este vehículo ya no está disponible.'},
                        status=status.HTTP_409_CONFLICT)
    return Response(CompraSerializer(compra).data, status=status.HTTP_201_CREATED)
