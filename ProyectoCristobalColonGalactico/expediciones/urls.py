from django.urls import path
from . import views

urlpatterns = [
    #Crud usuarios
    path('obtenerTodosUsuarios/', views.get_all_usuarios, name='get_all_usuarios'),
    path('obtenerUsuario/<int:id>/', views.get_usuario, name='get_usuario'),
    path('aniadirUsuario/', views.add_usuario, name='add_usuario'),
    path('modificarUsuario/<int:id>/', views.update_usuario, name='update_usuario'),
    path('eliminarUsuario/<int:id>/', views.delete_usuario, name='delete_usuario'),

    path('asignarMision/', views.asignar_mision, name='asignar_mision'),
    path('finalizarMision/', views.finalizar_mision, name='finalizar_mision'),
    path('consultarTripulacionMision/<int:id>/', views.consultar_tripulacion_mision, name='consultar_tripulacion_mision'),
    path('consultarExoplanetasCapitan/<int:id>/', views.consultar_exoplanetas_capitan, name='consultar_exoplanetas_capitan'),
]
