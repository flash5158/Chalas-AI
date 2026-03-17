#!/bin/bash
# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${RED}⚠️  WARNING: THIS WILL DELETE YOUR LOCAL AI AND ITS DATA ⚠️${NC}"
echo -e "${YELLOW}This includes:${NC}"
echo -e "1. The 'ia-local' project folder (code, memory, training data)."
echo -e "2. The virtual environment (dependencies)."
echo -e "3. The downloaded AI models (approx 15GB+ in ~/.cache/huggingface)."
echo ""
read -p "Are you sure you want to proceed? (y/N): " confirm

if [[ "$confirm" != "y" && "$confirm" != "Y" ]]; then
    echo "Deletion cancelled."
    exit 0
fi

echo -e "\n${YELLOW}[1/3] Removing Project Folder...${NC}"
rm -rf ia-local
echo "Done."

echo -e "\n${YELLOW}[2/3] Cleaning Hugging Face Model Cache...${NC}"
# This finds and removes the specific model to save space without nuking other AI projects if they exist
# If you want to delete ALL models, you would use: rm -rf ~/.cache/huggingface/hub
TARGET_MODEL="models--mlx-community--Qwen2.5-7B-Instruct-4bit"
CACHE_DIR="$HOME/.cache/huggingface/hub"

if [ -d "$CACHE_DIR/$TARGET_MODEL" ]; then
    rm -rf "$CACHE_DIR/$TARGET_MODEL"
    echo "Removed $TARGET_MODEL from cache."
else
    echo "Model not found in default cache (or already deleted)."
fi

# Also check for 1.5B model just in case
TARGET_MODEL_SMALL="models--Qwen--Qwen2.5-1.5B-Instruct"
if [ -d "$CACHE_DIR/$TARGET_MODEL_SMALL" ]; then
    rm -rf "$CACHE_DIR/$TARGET_MODEL_SMALL"
    echo "Removed $TARGET_MODEL_SMALL from cache."
fi

echo -e "\n${YELLOW}[3/3] Final Cleanup...${NC}"
echo -e "${GREEN}✅ Uninstallation Complete. ALL data has been removed.${NC}"
echo "You have reclaimed your disk space."
