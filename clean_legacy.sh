#!/bin/bash
# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${YELLOW}Finding outdated models to delete...${NC}"

# Define legacy models (INCLUDING the old MLX Qwen one)
LEGACY_MODELS=(
    "models--Qwen--Qwen2.5-7B-Instruct"
    "models--Qwen--Qwen2.5-1.5B-Instruct"
    "models--mlx-community--Qwen2.5-7B-Instruct-4bit" # Delete old Qwen to free up space for Dolphin
)

CACHE_DIR="$HOME/.cache/huggingface/hub"
FREED_SPACE=0

for model in "${LEGACY_MODELS[@]}"; do
    if [ -d "$CACHE_DIR/$model" ]; then
        echo -e "Deleting ${YELLOW}$model${NC}..."
        rm -rf "$CACHE_DIR/$model"
        echo -e "${GREEN}Deleted.${NC}"
        FREED_SPACE=1
    else
        echo "Model $model not found (already clean)."
    fi
done

if [ $FREED_SPACE -eq 1 ]; then
    echo -e "${GREEN}✅ Models cleaned. You saved space for the new Brain (Dolphin)!${NC}"
else
    echo "Nothing to delete."
fi
