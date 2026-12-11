$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$archive = Join-Path $PSScriptRoot 'local-dsh-campus-partner-0.3.0-preview.1.tgz'
if (!(Test-Path -LiteralPath $archive)) { throw '请先解压完整发行包。' }
$expected = ((Get-Content -LiteralPath (Join-Path $PSScriptRoot 'SHA256SUMS') -TotalCount 1) -split '\s+')[0]
$actual = (Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash.ToLowerInvariant()
if ($actual -ne $expected) { throw '归档校验失败，请重新下载。' }
$command = Get-Command dsh -ErrorAction SilentlyContinue
if (!$command) { throw '未在 PATH 找到官方 dsh。请先安装并配置 DeepSeek Harness CLI，然后执行本脚本。Windows 本版待真机验收。' }
& $command.Source plugin --profile desktop add $archive --offline --ignore-scripts --config.auto-install-peers=false
if ($LASTEXITCODE -ne 0) { throw 'DSH 插件安装失败，请保留输出。' }
Write-Host '请保存当前输入并重启 DSH，在侧边栏找到 校园协作。'
