"""Gelecekteki doğrulanmış sunucu için yerel API isteği; varsayılan güvenli kapalı."""
import httpx

class ContextCapabilityError(RuntimeError): pass

def strict_chat_payload(model, messages, options, *, server_controls_verified=False, output_schema=None):
    if not server_controls_verified:
        raise ContextCapabilityError('Sunucunun truncate=false ve shift=false davranışı doğrulanmadı; istek gönderilmedi.')
    body={'model':model,'messages':messages,'options':dict(options),'stream':False,'keep_alive':0,'truncate':False,'shift':False}
    if output_schema is not None: body['format']=output_schema
    return body

def strict_chat(client: httpx.Client, model, messages, options, *, server_controls_verified=False, output_schema=None):
    body=strict_chat_payload(model,messages,options,server_controls_verified=server_controls_verified,output_schema=output_schema)
    response=client.post('/api/chat',json=body)
    response.raise_for_status()
    return response.json()
