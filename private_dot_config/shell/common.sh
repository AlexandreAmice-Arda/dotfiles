alias codey='codex --yolo'
alias claudey='claude --dangerously-skip-permissions'

mkcd() {
    mkdir -p -- "$1" && cd -- "$1"
}

# Homebrew can precede ~/.local/bin on macOS.
herdr() {
    "$HOME/.local/bin/herdr" "$@"
}
