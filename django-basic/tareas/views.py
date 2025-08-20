from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import grpc
import tareas_pb2
import tareas_pb2_grpc
from google.protobuf import wrappers_pb2

GRPC_HOST = '172.16.2.231:50051'
def get_grpc_client():
    channel = grpc.insecure_channel(GRPC_HOST)
    return tareas_pb2_grpc.ServicioTareasStub(channel)
def inicio(request):
    """Vista básica de prueba"""
    return JsonResponse({
        'mensaje': '¡Hola Mundo! Gateway de Tareas Django funcionando',
        'timestamp': '2025-08-19T20:00:00Z',
        'puerto': 8000
    })

def salud(request):
    """Endpoint de salud del servicio"""
    return JsonResponse({
        'estado': 'ok',
        'servicio': 'Gateway Tareas Django',
        'version': '1.0.0'
    })

# TODO: Implementar las siguientes vistas usando gRPC:

@csrf_exempt
def listar_tareas(request):
    """GET /tareas - Listar tareas con paginación"""
    limite = int(request.GET.get('limite', 10))
    desplazamiento = int(request.GET.get('desplazamiento', 0))
    client = get_grpc_client()
    req = tareas_pb2.ListarTareasRequest(limite=limite, desplazamiento=desplazamiento)
    try:
        resp = client.ListarTareas(req)
        tareas_list = [
            {
                'id': t.id,
                'titulo': t.titulo,
                'descripcion': t.descripcion,
                'prioridad': t.prioridad,
                'completada': t.completada,
                'fecha_creacion': t.fecha_creacion,
                'fecha_actualizacion': t.fecha_actualizacion
            } for t in resp.datos
        ]
        return JsonResponse({'datos': tareas_list, 'total': resp.total})
    except grpc.RpcError as e:
        return JsonResponse({'error': e.details()}, status=500)

@csrf_exempt
def obtener_tarea(request, tarea_id):
    """GET /tareas/{id} - Obtener tarea por ID"""
    client = get_grpc_client()
    req = tareas_pb2.ObtenerTareaRequest(id=tarea_id)
    try:
        tarea = client.ObtenerTarea(req)
        return JsonResponse({
            'id': tarea.id,
            'titulo': tarea.titulo,
            'descripcion': tarea.descripcion,
            'prioridad': tarea.prioridad,
            'completada': tarea.completada,
            'fecha_creacion': tarea.fecha_creacion,
            'fecha_actualizacion': tarea.fecha_actualizacion
        })
    except grpc.RpcError as e:
        code = e.code().value[0]
        status = 404 if code == 5 else 400
        return JsonResponse({'error': e.details()}, status=status)

@csrf_exempt
def crear_tarea(request):
    """POST /tareas - Crear nueva tarea"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Método no permitido'}, status=405)
    
    try:
        data = json.loads(request.body)
    except Exception:
        return JsonResponse({'error': 'JSON inválido'}, status=400)
    titulo = data.get('titulo')
    if not titulo:
        return JsonResponse({'error': 'titulo_requerido'}, status=400)
    prioridad = data.get('prioridad', 1)
    if not (1 <= int(prioridad) <= 5):
        return JsonResponse({'error': 'prioridad_invalida'}, status=400)
    descripcion = data.get('descripcion', '')
    completada = data.get('completada', False)
    client = get_grpc_client()
    req = tareas_pb2.CrearTareaRequest(
        titulo=titulo,
        descripcion=descripcion,
        prioridad=int(prioridad),
        completada=bool(completada)
    )
    try:
        tarea = client.CrearTarea(req)
        return JsonResponse({
            'id': tarea.id,
            'titulo': tarea.titulo,
            'descripcion': tarea.descripcion,
            'prioridad': tarea.prioridad,
            'completada': tarea.completada,
            'fecha_creacion': tarea.fecha_creacion,
            'fecha_actualizacion': tarea.fecha_actualizacion
        }, status=201)
    except grpc.RpcError as e:
        return JsonResponse({'error': e.details()}, status=400)

@csrf_exempt
def actualizar_tarea(request, tarea_id):
    """PUT /tareas/{id} - Actualizar tarea completa"""
    if request.method != 'PUT':
        return JsonResponse({'error': 'Método no permitido'}, status=405)
    
    try:
        data = json.loads(request.body)
    except Exception:
        return JsonResponse({'error': 'JSON inválido'}, status=400)
    titulo = data.get('titulo')
    if not titulo:
        return JsonResponse({'error': 'titulo_requerido'}, status=400)
    prioridad = data.get('prioridad', 1)
    if not (1 <= int(prioridad) <= 5):
        return JsonResponse({'error': 'prioridad_invalida'}, status=400)
    descripcion = data.get('descripcion', '')
    completada = data.get('completada', False)
    client = get_grpc_client()
    req = tareas_pb2.ActualizarTareaRequest(
        id=tarea_id,
        titulo=titulo,
        descripcion=descripcion,
        prioridad=int(prioridad),
        completada=bool(completada)
    )
    try:
        tarea = client.ActualizarTarea(req)
        return JsonResponse({
            'id': tarea.id,
            'titulo': tarea.titulo,
            'descripcion': tarea.descripcion,
            'prioridad': tarea.prioridad,
            'completada': tarea.completada,
            'fecha_creacion': tarea.fecha_creacion,
            'fecha_actualizacion': tarea.fecha_actualizacion
        })
    except grpc.RpcError as e:
        return JsonResponse({'error': e.details()}, status=400)

@csrf_exempt
def modificar_tarea(request, tarea_id):
    """PATCH /tareas/{id} - Actualizar tarea parcial"""
    if request.method != 'PATCH':
        return JsonResponse({'error': 'Método no permitido'}, status=405)
    
    try:
        data = json.loads(request.body)
    except Exception:
        return JsonResponse({'error': 'JSON inválido'}, status=400)
    client = get_grpc_client()
    req = tareas_pb2.ModificarTareaRequest(id=tarea_id)
    campos = 0
    if 'titulo' in data:
        req.titulo.CopyFrom(wrappers_pb2.StringValue(value=data['titulo']))
        campos += 1
    if 'descripcion' in data:
        req.descripcion.CopyFrom(wrappers_pb2.StringValue(value=data['descripcion']))
        campos += 1
    if 'prioridad' in data:
        prioridad = int(data['prioridad'])
        if not (1 <= prioridad <= 5):
            return JsonResponse({'error': 'prioridad_invalida'}, status=400)
        req.prioridad.CopyFrom(wrappers_pb2.Int32Value(value=prioridad))
        campos += 1
    if 'completada' in data:
        req.completada.CopyFrom(wrappers_pb2.BoolValue(value=bool(data['completada'])))
        campos += 1
    if campos == 0:
        return JsonResponse({'error': 'sin_campos_para_actualizar'}, status=400)
    try:
        tarea = client.ModificarTarea(req)
        return JsonResponse({
            'id': tarea.id,
            'titulo': tarea.titulo,
            'descripcion': tarea.descripcion,
            'prioridad': tarea.prioridad,
            'completada': tarea.completada,
            'fecha_creacion': tarea.fecha_creacion,
            'fecha_actualizacion': tarea.fecha_actualizacion
        })
    except grpc.RpcError as e:
        return JsonResponse({'error': e.details()}, status=400)

@csrf_exempt
def eliminar_tarea(request, tarea_id):
    """DELETE /tareas/{id} - Eliminar tarea"""
    if request.method != 'DELETE':
        return JsonResponse({'error': 'Método no permitido'}, status=405)
    
    client = get_grpc_client()
    req = tareas_pb2.EliminarTareaRequest(id=tarea_id)
    try:
        client.EliminarTarea(req)
        return JsonResponse({'resultado': 'eliminado'})
    except grpc.RpcError as e:
        code = e.code().value[0]
        status = 404 if code == 5 else 400
        return JsonResponse({'error': e.details()}, status=status)