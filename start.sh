#!/bin/bash

# define venv
VENV_NAME=".venv"

echo "Checking the enviornment..."

# check python3
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Please install Python 3."
    exit 1
fi

# check and create
if [ ! -d "$VENV_NAME" ]; then
    echo "No venv found. Creating ($VENV_NAME)..."
    python3 -m venv "$VENV_NAME"
fi

# activate
source "$VENV_NAME/bin/activate"

# check
if [ -f "requirements.txt" ]; then
    echo "checking requirements.txt..."
    pip install --upgrade pip
    pip install -r requirements.txt
else
    echo "Warning: no requirements.txt found, skipping installation process."
fi

echo "Enviornment ready!"
echo "------------------------------------------------"

# finally, run!!! oh and also passing the arguments.
python3 decrypt.py "$@"

# deactivate after using
deactivate