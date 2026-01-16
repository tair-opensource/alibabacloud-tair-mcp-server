#!/bin/bash

set -e

# Check if ruff is installed
if ! command -v ruff &> /dev/null; then
    echo "Error: ruff is not installed"
    exit 1
fi

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Directories to format
DIRS=(
    "tair_mcp_server/src"
    "tair_openapi_mcp_server/src"
)

# Format all directories
for dir in "${DIRS[@]}"; do
    if [ -d "$dir" ]; then
        ruff format "$dir" > /dev/null 2>&1
    fi
done
