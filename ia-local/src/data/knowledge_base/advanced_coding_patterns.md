# ADVANCED CODING PATTERNS: STAFF ENGINEER LEVEL

Este documento contiene patrones de diseño y heurísticas de programación avanzada extralíndas de modelos como Kimi 2.5 y Gemini 1.5/3.1 Pro para ser inyectadas en el contexto de J.A.R.V.I.S.

## 1. Patrón OOM-Prevention (Manejo de Memoria)
Cuando trabajes con MLX o procesamiento de datos masivos en Apple Silicon (8GB-16GB):
- Siempre usa `mx.clear_cache()` y `gc.collect()` tras cada operación pesada.
- Prefiere generadores (`yield`) sobre listas masivas en memoria.
- Ejemplo de carga perezosa:
```python
def stream_process(data_path):
    with open(data_path, 'r') as f:
        for line in f:
            yield process(line)
```

## 2. Tipado Estricto y Validación (Pydantic / Type Hints)
No escribas funciones sin tipos. Usa Pydantic para validar entradas de API.
```python
from pydantic import BaseModel, Field
from typing import Optional

class UserConfig(BaseModel):
    id: int = Field(..., gt=0)
    name: str = Field(..., min_length=2)
    mode: Optional[str] = "standard"
```

## 3. Concurrencia y Asyncio (FastAPI Style)
Usa `async/await` para operaciones de E/S bloqueantes.
```python
import asyncio
import aiofiles

async def async_read_log(path):
    async with aiofiles.open(path, mode='r') as f:
        contents = await f.read()
        return contents
```

## 4. Principios SOLID en Python
- **S (Single Responsibility)**: Una clase, una misión.
- **O (Open/Closed)**: Abierto a extensión, cerrado a modificación.
- **L (Liskov Substitution)**: Las subclases deben ser intercambiables por sus padres.
- **I (Interface Segregation)**: Muchas interfaces específicas son mejores que una general.
- **D (Dependency Inversion)**: Depende de abstracciones, no de concreciones.

## 5. Arquitectura de Razonamiento (CoT)
Antes de devolver código, el modelo debe:
1. Definir el **Input/Output**.
2. Identificar el **Algoritmo** principal (O(N) preferido).
3. Listar 3 **Edge Cases** potenciales.
4. Escribir el código final.
