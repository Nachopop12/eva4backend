from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import api, views

urlpatterns = [
    path('api/registro/', api.registro, name='api_registro'),
    path('api/token/', TokenObtainPairView.as_view(), name='api_token'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='api_token_refresh'),
    path('api/autos/', api.autos, name='api_autos'),
    path('api/autos/<int:id>/', api.detalle_auto, name='api_detalle_auto'),
    path('api/compras/', api.compras, name='api_compras'),
    path('', views.inicio, name='inicio'),
    path('registro/', views.registro, name='registro'),
    path('nosotros/', views.nosotros, name='nosotros'),
    path('autos/', views.autos, name='autos'),
    path('autos/crear/', views.crear, name='crear'),
    path('autos/editar/<int:id>/', views.editar, name='editar'),
    path('autos/eliminar/<int:id>/', views.eliminar, name='eliminar'),
    path('autos/comprar/<int:id>/', views.comprar, name='comprar'),
    path('mis-compras/', views.mis_compras, name='mis_compras'),
    
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
