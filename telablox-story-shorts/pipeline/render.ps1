# Renders blender/<name>.blend to frames_hq/f_####.jpg with auto-resume (the 4 GB GPU sometimes resets),
# BelowNormal priority so the PC stays usable. Re-run any time: finished frames are skipped.
# usage: powershell -ExecutionPolicy Bypass -File render.ps1 [-Blend the_last_laugh.blend] [-End 2310]
param([string]$Blend = "the_last_laugh.blend", [int]$End = 0, [string]$Out = "frames_hq")
$ErrorActionPreference = "Continue"
$Blender = if ($env:BLENDER) { $env:BLENDER } else { "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" }
Set-Location (Join-Path $PSScriptRoot "blender")
New-Item -ItemType Directory -Force (Join-Path $PSScriptRoot $Out) | Out-Null
$range = if ($End -gt 0) { @("-s", "1", "-e", "$End") } else { @() }
for ($try = 1; $try -le 30; $try++) {
  $p = Start-Process -FilePath $Blender -PassThru -NoNewWindow -RedirectStandardOutput (Join-Path $PSScriptRoot "$Out\render.log") `
       -ArgumentList (@("-b", $Blend, "-P", "gentle.py", "-o", "//../$Out/f_####", "-F", "JPEG") + $range + @("-a"))
  Start-Sleep 3; try { $p.PriorityClass = "BelowNormal" } catch {}
  $p.WaitForExit()
  if ($p.ExitCode -eq 0) { Write-Host "render done"; break }
  Write-Host "blender exited with $($p.ExitCode) (GPU reset?) - resuming in 10 s, try $try"; Start-Sleep 10
}
