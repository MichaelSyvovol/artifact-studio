set -e
mkdir -p dotfiles/git dotfiles/shell
cat > dotfiles/git/.gitconfig <<'EOF'
[core]
    autocrlf = input
[pull]
    rebase = true
[alias]
    lg = log --oneline --graph --decorate
EOF
cat > dotfiles/shell/.bashrc <<'EOF'
export EDITOR=vim
alias ll='ls -la'
eval "$(starship init bash)"
EOF
cat > dotfiles/install.sh <<'EOF'
#!/usr/bin/env bash
ln -sf "$PWD/git/.gitconfig" ~/.gitconfig
ln -sf "$PWD/shell/.bashrc" ~/.bashrc
EOF
