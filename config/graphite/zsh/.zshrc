# SPDX-License-Identifier: CC0-1.0
unset ZDOTDIR

bindkey -e
setopt NO_BEEP AUTO_CD INTERACTIVE_COMMENTS COMPLETE_IN_WORD NO_BANG_HIST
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
bindkey '^H' backward-kill-word

graphite_prompt() {
    local previous=$? branch
    PROMPT='%F{14}%~%f'
    if (( $+commands[git] )) && branch=$(git symbolic-ref --quiet --short HEAD 2>/dev/null); then
        PROMPT+="  %F{13} ${branch//\%/%%}%f"
    fi
    PROMPT+=$'\n'
    (( previous == 0 )) || PROMPT+='%F{9}✗ %f'
    PROMPT+='%F{13}❯ %f'
}
add-zsh-hook precmd graphite_prompt
