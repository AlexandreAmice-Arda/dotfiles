alias codey='codex --yolo'
alias claudey='claude --dangerously-skip-permissions'

mkcd() {
    mkdir -p "$1" && cd "$1"
}

# Herdr's local client draws remote sessions too, so give --remote attaches the
# Linux-coloured client config to tell them apart from local workspaces.
herdr() {
    case " $* " in
        *" --remote "*|*" --remote="*)
            HERDR_CONFIG_PATH="${HERDR_CONFIG_PATH:-$HOME/.config/herdr/remote-client.toml}" \
                command herdr "$@"
            ;;
        *) command herdr "$@" ;;
    esac
}
