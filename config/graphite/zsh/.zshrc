# SPDX-License-Identifier: CC0-1.0
unset ZDOTDIR

bindkey -e
setopt NO_BEEP AUTO_CD INTERACTIVE_COMMENTS COMPLETE_IN_WORD NO_BANG_HIST
typeset -U path
path=("$HOME/.local/bin" $path)
setopt SHARE_HISTORY HIST_IGNORE_ALL_DUPS HIST_FIND_NO_DUPS HIST_REDUCE_BLANKS HIST_VERIFY
HISTSIZE=50000
SAVEHIST=50000
typeset graphite_state=${XDG_STATE_HOME:-$HOME/.local/state}/graphite-shell
typeset graphite_cache=${XDG_CACHE_HOME:-$HOME/.cache}/graphite-shell
[[ $graphite_state == /* ]] || graphite_state=$HOME/.local/state/graphite-shell
[[ $graphite_cache == /* ]] || graphite_cache=$HOME/.cache/graphite-shell
(umask 077; mkdir -p -- "$graphite_state" "$graphite_cache")
HISTFILE=$graphite_state/history
autoload -Uz compinit add-zsh-hook
compinit -d "$graphite_cache/zcompdump"
unset graphite_state graphite_cache

zstyle ':completion:*' menu select
zstyle ':completion:*' matcher-list 'm:{a-zA-Z}={A-Za-z}' 'r:|[._-]=* r:|=*'
bindkey '^[[H' beginning-of-line
bindkey '^[[F' end-of-line
bindkey '^[OH' beginning-of-line
bindkey '^[OF' end-of-line
bindkey '^[[3~' delete-char
bindkey '^[[1;5D' backward-word
bindkey '^[[1;5C' forward-word
bindkey '^[^[[D' backward-word
bindkey '^[^[[C' forward-word
bindkey '^H' backward-kill-word

# Foot's modified-key sequences are distinct from ordinary Enter.
bindkey '\e[27;5;13~' accept-line
_graphite_ignore_key() { return 0; }
zle -N _graphite_ignore_key
for _graphite_keycode in 59 39 46 44; do
    bindkey "\e[27;5;${_graphite_keycode}~" _graphite_ignore_key
done
unset _graphite_keycode

# Optional visualizers. Keep the originating interactive shell alive.
# These cell dimensions can be overridden for other display/font combinations.
_graphite_visualizer() {
    foot --fullscreen -o pad=0x0 \
        -o "line-height=${GRAPHITE_VISUALIZER_LINE_HEIGHT:-20px}" \
        -o "letter-spacing=${GRAPHITE_VISUALIZER_LETTER_SPACING:-1px}" \
        -- "$@"
}
if [[ -x /usr/bin/cava ]]; then
    cava() { _graphite_visualizer /usr/bin/cava "$@" }
fi
if [[ -x /usr/bin/cmatrix ]]; then
    cm() {
        _graphite_visualizer sh -c '
            unset LINES COLUMNS
            export TERM=xterm-256color
            printf "\033]4;0;#000000\007\033]11;#000000\007"
            sleep 0.2
            exec /usr/bin/cmatrix -ab -u 3 -C white "$@"
        ' sh "$@"
    }
fi

alias ll='ls -lah'
alias la='ls -A'
alias l='ls -lh'
alias ..='cd ..'
mkcd() { mkdir -p -- "$1" && cd -- "$1" }

graphite_prompt() {
    local previous=$? branch
    PROMPT='%F{7}%~%f'
    if (( $+commands[git] )); then
        branch=$(git symbolic-ref --quiet --short HEAD 2>/dev/null) ||
            branch=$(git rev-parse --short HEAD 2>/dev/null) || branch=
        [[ -z $branch ]] || PROMPT+=" %F{8}(${branch//\%/%%})%f"
    fi
    (( previous == 0 )) || PROMPT+=' %F{9}✗%f'
    PROMPT+=' ❯ '
}
add-zsh-hook precmd graphite_prompt
