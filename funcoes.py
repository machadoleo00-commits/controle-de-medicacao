from database import *
import datetime


def inicio_tratamento(id):
    inicio = datetime.datetime.fromisoformat(listar_inicio_medicamento(id)[0])
    return inicio

def intervalo_medicamento(id):
    posologia = listar_posologia_medicamento(id)[0]
    intervalo = 24/posologia
    return intervalo

def fim_tratamento_medicamento(id):
    inicio = inicio_tratamento(id)
    tempo = listar_tempo_medicamento(id)[0]
    fim = inicio + datetime.timedelta(days=tempo)
    return fim

def proxima_dose(id):
    inicio = inicio_tratamento(id)
    fim = fim_tratamento_medicamento(id)
    intervalo = intervalo_medicamento(id)  
    tratamento = inicio + datetime.timedelta(hours=intervalo)
    while tratamento <= fim:
        if tratamento >= datetime.datetime.now():
            return tratamento
        else:
            tratamento += datetime.timedelta(hours=intervalo)
    return None

def formatar_duracao(duracao):
    final = duracao.replace('day', 'dia')
    return final



            
def ultima_dose_passada(id):
    inicio = inicio_tratamento(id)
    fim = fim_tratamento_medicamento(id)
    intervalo = intervalo_medicamento(id)  
    tratamento = inicio + datetime.timedelta(hours=intervalo)
    ultima_dose = None
    while tratamento <= fim:
        if tratamento <= datetime.datetime.now():
            ultima_dose = tratamento
        else:
            break
        tratamento += datetime.timedelta(hours=intervalo)
    return ultima_dose

def formatar_horario_dose(horario):
    if horario is None:
        return None
    else:
        return horario.strftime("%Y-%m-%d %H:%M")

    
def estado_dose(id):
    agora = datetime.datetime.now()
    ultima= ultima_dose_passada(id)
    if fim_tratamento_medicamento(id) < agora:
        return "Finalizado"
    elif ultima is None:
        return "Aguardando"
    elif dose_confirmada(id, formatar_horario_dose(ultima)):
        return "Confirmado"
    else:
        if agora - ultima > datetime.timedelta(minutes=10):
            return "Atrasado"
        else: 
            return "Hora_de_tomar"


def resumo_tratamento(usuario_id):
    resultado = []
    for linha in listar_medicamentos(usuario_id):
        id = linha[0]
        nome = linha[1]
        posologia = linha[2]
        proxima_data = proxima_dose(id)
        estado = estado_dose(id)
        if proxima_data:
            proxima = proxima_data - datetime.datetime.now()
            proxima = str(proxima).split('.')[0]
        else:
            proxima = None
        final = fim_tratamento_medicamento(id) - datetime.datetime.now()
        if final <= datetime.timedelta(days=0):
            final = None
        else: 
            final = str(final).split('.')[0]
            final = formatar_duracao(final)
        resultado.append({'medicamento': nome, 'posologia': posologia, 'proxima_dose': proxima, 'final_do_tratamento': final, 'id': id, 'estado': estado})
    return resultado