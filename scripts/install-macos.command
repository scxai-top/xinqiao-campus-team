#!/bin/zsh
set -e
cd "${0:A:h}"
launcher='/Applications/DeepSeek Harness.app/Contents/Resources/runtime/cli/bin/dsh'
if [[ ! -x "$launcher" ]]; then
  echo '请先安装官方 DeepSeek Harness，或手动用 dsh plugin --profile desktop add 安装本目录 tgz。'
  read '?按回车关闭'
  exit 1
fi
archive="$PWD/local-dsh-campus-partner-0.3.0-preview.2.tgz"
if [[ ! -f "$archive" ]]; then
  echo '请将本安装脚本与原生插件 tgz 放在同一个目录。'
  exit 1
fi
shasum -a 256 -c SHA256SUMS
"$launcher" plugin --profile desktop add "$archive" --offline --ignore-scripts --config.auto-install-peers=false
echo '已写入桌面 Profile。请保存当前输入并退出、重新打开 DSH，在左侧找到“校园协作”。'
read '?按回车关闭'
