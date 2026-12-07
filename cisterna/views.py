import json
import logging


from django.conf import settings
from django.core.mail import send_mail
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST


from usuarios.models import Usuario
from .models import Cisterna, LecturaSensor

logger = logging.getLogger(__name__)


def avisar_por_correo(cisterna,lectura):
    destinatarios = Usuario.objects.filter(cargo__in=[Usuario.Cargo.ADMIN, Usuario.Cargo.SECRETARIO], is_active=True)
    
    correos = [u.email for u in destinatarios if u.email]
    
    if not correos:
        return
    
    send_mail(
        subject=f"FundoTask: cisterna en estado {cisterna.estadoAlerta.upper()}",
        message=(
            f"La cisterna está en {lectura.porcentajeLlenado}% "
            f"({cisterna.estadoAlerta}). \n"
            f"Revisa el sistema FundoTask para más detalles."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=correos,
        fail_silently=False
    )

@csrf_exempt
@require_POST
def api_lecturas(request):
    
    
    if request.headers.get("X-API-KEY") != settings.SENSOR_API_KEY:
        return JsonResponse({"error": "No autorizado"}, status=401)
    
    try:
        data = json.loads(request.body)
        nivel_agua = float(data["nivelAgua"])
        porcentaje = int(data["porcentajeLlenado"])
    except (ValueError, KeyError, TypeError):
        return JsonResponse({"error": "Datos inválidos"}, status=400)
    
    if not 0 <= porcentaje <= 100:
        return JsonResponse({"error": "Porcentaje fuera de rango"}, status=400)
    
    cisterna = Cisterna.obtener()
    
    lectura = LecturaSensor.objects.create(
        cisterna=cisterna,
        nivelAgua=nivel_agua,
        porcentajeLlenado=porcentaje,
    )

    if cisterna.evaluarAlertas(lectura):
        # La lectura y la alerta ya están guardadas: un fallo del correo no debe botar la API
        try:
            avisar_por_correo(cisterna, lectura)
        except Exception:
            logger.exception("No se pudo enviar el correo de alerta de la cisterna")

    return JsonResponse({"ok": True, "estado": cisterna.estadoAlerta}, status=201)