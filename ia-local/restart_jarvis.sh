#!/bin/bash
echo "🛡️ JARVIS: Limpiando instancias antiguas del bot..."
pkill -9 -f python3
sleep 2
echo "🚀 Reiniciando JARVIS con Protocolo de Control Total..."
python3 src/main.py --telegram
