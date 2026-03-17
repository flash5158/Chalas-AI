#!/bin/bash

# ==========================================
# J.A.R.V.I.S. AUTO-BOOT SCRIPT (BACKGROUND)
# ==========================================

# 1. Configurar Rutas Absolutas
PROJECT_DIR="/Users/jaimeadolfochalasminaya/Desktop/Proyectos/jarvis-ai/ia-local"
VENV_PATH="$PROJECT_DIR/venv/bin/activate"
LOG_FILE="$PROJECT_DIR/logs/boot_log_$(date +%Y%m%d_%H%M%S).log"

# Crear directorio de logs si no existe
mkdir -p "$PROJECT_DIR/logs"

echo "🚀 Iniciando J.A.R.V.I.S. en segundo plano..."
echo "📂 Directorio: $PROJECT_DIR"

# 2. Entrar al Proyecto
cd "$PROJECT_DIR" || exit

# 3. Activar Entorno Virtual
if [ -f "$VENV_PATH" ]; then
    source "$VENV_PATH"
else
    echo "❌ Error: Venv no encontrado en $VENV_PATH"
    # Intentar buscar python en venv/bin/python3
    if [ -f "$PROJECT_DIR/venv/bin/python3" ]; then
        PYTHON_EXE="$PROJECT_DIR/venv/bin/python3"
    else
        PYTHON_EXE="python3"
    fi
fi

# 4. Configurar Variables de Entorno (Estabilidad Metal/CPU)
export KMP_DUPLICATE_LIB_OK=TRUE

# 5. Ejecutar en Segundo Plano (Nohup para que no se cierre al cerrar la terminal)
# Redirigir stdout y stderr al log
nohup ${PYTHON_EXE:-python3} src/main.py > "$LOG_FILE" 2>&1 &

# 6. Guardar PID
BOT_PID=$!
echo "$BOT_PID" > "$PROJECT_DIR/.bot_pid"

echo "✅ J.A.R.V.I.S. está ONLINE (PID: $BOT_PID)."
echo "📜 Registro de arranque: $LOG_FILE"
echo "------------------------------------------"
# Notificación de escritorio (macOS)
osascript -e 'display notification "J.A.R.V.I.S. está Online y listo para recibir órdenes." con título "Núcleo Ejecutivo Activo"'
