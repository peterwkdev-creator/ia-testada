param([string]$acao, [string]$arg = '')
# Filmagem do post 33: janela de console com o claude interativo, gravada pelo ffmpeg.
$ErrorActionPreference = 'Stop'
$dir = 'C:\Users\Peter\AppData\Local\Temp\claude\7c3ed0b13ea7a781\59a1de4d-df21-425f-8bee-2028619da38a\scratchpad\film'
New-Item -ItemType Directory -Force $dir | Out-Null
$estado = Join-Path $dir 'estado.json'
$ffmpeg = (Get-Command ffmpeg).Source
Add-Type -AssemblyName System.Windows.Forms
Add-Type @'
using System; using System.Runtime.InteropServices;
public class W {
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool MoveWindow(IntPtr h, int x, int y, int w, int hh, bool r);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("kernel32.dll")] public static extern bool AttachConsole(uint p);
  [DllImport("kernel32.dll")] public static extern bool FreeConsole();
  [DllImport("kernel32.dll")] public static extern IntPtr GetConsoleWindow();
  public struct RECT { public int L, T, R, B; }
}
'@
[W]::SetProcessDPIAware() | Out-Null

function Janela {
  $e = Get-Content $estado | ConvertFrom-Json
  return [IntPtr][long]$e.hwnd
}
function Frente {
  $h = Janela
  [W]::ShowWindow($h, 9) | Out-Null
  [W]::SetForegroundWindow($h) | Out-Null
  Start-Sleep -Milliseconds 300
}
function Escapar([string]$t) {
  $s = ''
  foreach ($c in $t.ToCharArray()) {
    if ('+^%~(){}[]'.Contains([string]$c)) { $s += '{' + $c + '}' } elseif ($c -eq '/') { $s += '{DIVIDE}' } else { $s += $c }
  }
  return $s
}
function Regiao {
  $r = New-Object W+RECT
  [W]::GetWindowRect((Janela), [ref]$r) | Out-Null
  $w = ($r.R - $r.L); $h = ($r.B - $r.T)
  $w -= $w % 2; $h -= $h % 2
  return @($r.L, $r.T, $w, $h)
}

switch ($acao) {
  'abrir' {
    # $arg = pasta do projeto; o console abre com titulo fixo e o claude dentro
    $nomes = @(Get-ChildItem env: | Where-Object { $_.Name -match '^(CLAUDE|ANTHROPIC)' } | ForEach-Object { $_.Name })
    foreach ($n in $nomes) { [Environment]::SetEnvironmentVariable($n, $null, 'Process') }
    Copy-Item "$dir\filmagem-settings.json" "$env:TEMP\fm33.json" -Force
    $cmd = "title FILMAGEM-33 && cd /d $arg && cls && %USERPROFILE%\.local\bin\claude.exe --model claude-opus-5-5 --setting-sources project,local --settings %TEMP%\fm33.json --strict-mcp-config"
    $p = Start-Process conhost.exe -ArgumentList "cmd.exe /k $cmd" -PassThru
    $h = [IntPtr]::Zero
    for ($i = 0; $i -lt 50 -and $h -eq [IntPtr]::Zero; $i++) {
      Start-Sleep -Milliseconds 200
      $q = Get-CimInstance Win32_Process -Filter "ParentProcessId=$($p.Id) AND Name='cmd.exe'"
      if ($q) { [W]::FreeConsole() | Out-Null; if ([W]::AttachConsole($q.ProcessId)) { $h = [W]::GetConsoleWindow(); [W]::FreeConsole() | Out-Null } }
    }
    if ($h -eq [IntPtr]::Zero) { throw 'janela do console nao achada' }
    [W]::MoveWindow($h, 40, 40, 980, 720, $true) | Out-Null
    @{ hwnd = [long]$h; pid = $p.Id } | ConvertTo-Json | Set-Content $estado
    "aberta hwnd=$h pid=$($p.Id)"
  }
  'gravar' {
    Frente
    $g = Regiao
    $saida = Join-Path $dir 'filmagem-33.mkv'
    $a = "-y -f gdigrab -framerate 30 -draw_mouse 0 -offset_x $($g[0]) -offset_y $($g[1]) -video_size $($g[2])x$($g[3]) -i desktop -t 900 -c:v libx264 -preset ultrafast -crf 18 -pix_fmt yuv420p `"$saida`""
    $f = Start-Process $ffmpeg -ArgumentList $a -PassThru -WindowStyle Hidden -RedirectStandardError (Join-Path $dir 'ffmpeg.log')
    $e = Get-Content $estado | ConvertFrom-Json
    @{ hwnd = $e.hwnd; pid = $e.pid; ffmpeg = $f.Id } | ConvertTo-Json | Set-Content $estado
    "gravando ffmpeg=$($f.Id) regiao=$($g -join ',')"
  }
  'texto' { Frente; [System.Windows.Forms.SendKeys]::SendWait((Escapar $arg)); 'ok' }
  'teclas' { Frente; [System.Windows.Forms.SendKeys]::SendWait($arg); 'ok' }
  'quadro' {
    Frente
    $g = Regiao
    $png = Join-Path $dir "$arg.png"
    & $ffmpeg -y -loglevel error -f gdigrab -draw_mouse 0 -offset_x $g[0] -offset_y $g[1] -video_size "$($g[2])x$($g[3])" -i desktop -frames:v 1 -vf 'scale=iw*0.75:-2' $png
    $png
  }
  'parar' {
    $e = Get-Content $estado | ConvertFrom-Json
    Stop-Process -Id $e.ffmpeg -Force
    'parado'
  }
}
