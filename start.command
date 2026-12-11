#!/bin/zsh
cd "${0:A:h}" || exit 1
if [[ ! -x .venv/bin/python ]]; then
  echo '请先按 README 安装运行环境。'
  exit 1
fi
exec .venv/bin/python -m xinqiao.launch
