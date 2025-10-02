#!/bin/bash
# run_translation.sh
# Simple script to run gpt_translate.py on a specified .tex file
# Modify the variables below before running

# ====== USER CONFIGURATION ======
# Path to your virtual environment
VENV_PATH="$HOME/Dropbox/gpt_api/gpt-env"

# Path to your translation script
SCRIPT_PATH="$HOME/Dropbox/gpt_api/gpt_translate.py"

# Path to the LaTeX file you want to translate
TEX_FILE="$HOME/Dropbox/teaching/eco8000/slides/3_sd/tex/eco8000_sd.tex"

# Batch size for translation
BATCH_SIZE=5
# ====== END USER CONFIGURATION ======

# Activate virtual environment
echo "Activating virtual environment at $VENV_PATH..."
source "$VENV_PATH/bin/activate"

# Run translation
echo "Translating $TEX_FILE with batch size $BATCH_SIZE..."
python3 "$SCRIPT_PATH" "$TEX_FILE" "$BATCH_SIZE"

# Deactivate virtual environment
echo "Deactivating virtual environment..."
deactivate

echo "Done!"
