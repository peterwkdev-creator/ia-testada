param([string]$Modo = "", [string]$Passos = "", [string]$De = "", [switch]$Seco, [switch]$Zerar,
      [string[]]$Anota = @(), [int]$Rows = 0,
      [string]$Titulo = "", [string]$Arg = "", [int]$Fps = 30, [switch]$Enter,
      [int]$Segundos = 0, [string]$Png = "", [switch]$SemToque,
      [string]$Acao = "clicar", [string]$Nome = "", [string]$Linha = "",
      [string]$Cartao = "", [switch]$StatusConferido)
# Filmagem no app, script único do lote 40 e 41 (seção "Uma sentada para o lote" do
# post-41-uma-coisa/roteiro-video.md). Base: filmar-39.ps1; as constantes do post (título, pasta, linhas,
# pasta de saída, teto, cola, regra dos cartões, passos) vêm de -Passos <json>.
# (O filmar.ps1 antigo, do post 33, ficou como filmar-33.ps1, md5 ade58f7c.)
#
# Modos: terminal, foto, gravar, parar, digitar, colar, tecla, uia, zoom-ler (os do 39) e:
#   passos  executa a lista do JSON a partir de -De <id> (ou do estado salvo): só passos "terminal" e
#           "app"; para em cada "pkd" e devolve o controle (código 10, imprime o id para retomar);
#           "espera" não visto dentro do teto do passo = para com trava-<id> (código 11).
#           -Seco: só lê o JSON e lista os passos até o 1º "pkd", sem digitar nem abrir nada.
#           -Anota NOME=valor guarda um valor no estado (ex.: APP=<título da pop-out>); -Zerar apaga o estado.
#   regra   avalia -Cartao "Ferramenta(argumento)" pela regra_cartao do JSON, sem janela e sem clique.
# Códigos: 0 fim; 1 modo; 2 parâmetro; 3 janela fora da frente; 4 SendInput; 5 recusa por regra;
#          6 UIA ambígua ou cartão não visto na tela; 7 cartão sem linha na regra (parar o take);
#          10 parada "pkd"; 11 trava-<id>.
$ErrorActionPreference = "Stop"
$raizScript = Split-Path -Parent $MyInvocation.MyCommand.Path
$utf8 = New-Object Text.UTF8Encoding $false
$cfg = $null; $cfgPath = ""; $cfgDir = $raizScript
if ($Passos) {
  if (-not (Test-Path -LiteralPath $Passos)) { Write-Host "ABORTA: -Passos '$Passos' não existe"; exit 2 }
  $cfgPath = (Resolve-Path -LiteralPath $Passos).Path; $cfgDir = Split-Path -Parent $cfgPath
  $cfg = [IO.File]::ReadAllText($cfgPath, $utf8) | ConvertFrom-Json
}
if (-not $Modo -and $Seco) { $Modo = "passos" }
$post = if ($cfg) { [string]$cfg.post } else { "avulso" }
$nomeDir = if ($cfg -and $cfg.dir) { [string]$cfg.dir } else { "film-avulso" }
$dir = if ([IO.Path]::IsPathRooted($nomeDir)) { $nomeDir } else { Join-Path $raizScript $nomeDir }
if (-not $Seco) { New-Item -ItemType Directory -Force $dir | Out-Null }
$log = Join-Path $dir "log-$post.txt"
$estadoArq = Join-Path $dir "estado-$post.json"
$logTerm = Join-Path $dir "terminal-$post.log"
$tituloTerm = if ($cfg) { [string]$cfg.terminal.titulo } else { "" }
if (-not $Titulo -and $Modo -in @("terminal", "digitar")) { $Titulo = $tituloTerm }
$tetoTake = if ($cfg -and $cfg.teto_s) { [int]$cfg.teto_s } else { 600 }
if ($Segundos -le 0) { $Segundos = $tetoTake + 120 }
# Nomes que o modo uia nunca clica: "Sempre permitir" muda a sessão para Aceitar edições; a opção de auto
# mode e a de pular permissões tiram o Manual. "autoriz..." não entra na recusa. Mais os do JSON.
$proibido = '(?i)sempre permitir|always allow|\bauto(?!ri[zs])|bypass|ignorar (as )?permiss|pular (as )?permiss|skip permission|dangerously'
if ($cfg -and $cfg.regra_cartao -and $cfg.regra_cartao.proibido) {
  foreach ($x in @($cfg.regra_cartao.proibido)) { $proibido += "|" + [regex]::Escape([string]$x) }
}
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices;
public class W {
  public delegate bool EP(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern bool EnumWindows(EP f, IntPtr l);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern void keybd_event(byte k, byte s, uint f, UIntPtr e);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, int x, int y, uint d, UIntPtr e);
  [DllImport("user32.dll")] public static extern IntPtr WindowFromPoint(PT p);
  [DllImport("user32.dll")] public static extern IntPtr GetAncestor(IntPtr h, uint f);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  [StructLayout(LayoutKind.Sequential)] public struct PT { public int X, Y; }
  // Digitação por caractere Unicode (KEYEVENTF_UNICODE): não depende do layout do teclado
  // (no ABNT2 o SendKeys perdeu a "/", 20/12).
  [StructLayout(LayoutKind.Sequential)] public struct KI { public ushort vk, sc; public uint fl, tm; public IntPtr ex; }
  [StructLayout(LayoutKind.Explicit, Size = 40)] public struct IN { [FieldOffset(0)] public uint tipo; [FieldOffset(8)] public KI k; }
  [DllImport("user32.dll", SetLastError = true)] public static extern uint SendInput(uint n, IN[] i, int t);
  public static uint Tecla(char c) {
    IN[] v = new IN[2];
    v[0].tipo = 1; v[0].k.sc = c; v[0].k.fl = 4;
    v[1].tipo = 1; v[1].k.sc = c; v[1].k.fl = 4 | 2;
    return SendInput(2, v, Marshal.SizeOf(typeof(IN)));
  }
}
"@
[void][W]::SetProcessDPIAware()
# Write-Host, não saída: as funções que devolvem valor não levam a linha do log junto.
function Write-Log($t) {
  $l = (Get-Date -Format "HH:mm:ss.fff") + " [$Modo] " + $t
  if (-not $Seco) { Add-Content -Path $log -Value $l -Encoding UTF8 }
  Write-Host $l
}

function Find-Janela($t) {
  if (-not $t) { Write-Log "ABORTA: falta o título da janela"; exit 2 }
  # O delegate do EnumWindows não enxerga as variáveis da função: busca e lista no escopo do script.
  $script:busca = $t; $script:achadas = New-Object System.Collections.ArrayList
  [W]::EnumWindows({ param($h, $l)
    if ([W]::IsWindowVisible($h)) { $sb = New-Object Text.StringBuilder 512; [void][W]::GetWindowText($h, $sb, 512)
      # o mintty completa o título com espaços duros (160): comparar sem eles
      if ($sb.ToString().TrimEnd([char]160, [char]32) -eq $script:busca) { [void]$script:achadas.Add($h) } }
    $true }, [IntPtr]::Zero) | Out-Null
  $achadas = $script:achadas
  if ($achadas.Count -ne 1) { Write-Log "ABORTA: $($achadas.Count) janelas com o título '$t'"; exit 2 }
  return $achadas[0]
}
function Set-Frente($h) {
  if ($SemToque) {
    Start-Sleep -Milliseconds 200
    $f = [W]::GetForegroundWindow()
    if ($f -ne $h) { Write-Log "ABORTA (-SemToque): frente=$f, esperado=$h"; exit 3 }
    return
  }
  if ([W]::GetForegroundWindow() -ne $h) {
    # Toque de Shift (não Alt) para liberar o SetForegroundWindow: o Alt solto comia a 1ª letra (20/12).
    [W]::keybd_event(0x10, 0, 0, [UIntPtr]::Zero); [W]::keybd_event(0x10, 0, 2, [UIntPtr]::Zero)
    Start-Sleep -Milliseconds 100
    [void][W]::SetForegroundWindow($h)
  }
  Start-Sleep -Milliseconds 400
  $f = [W]::GetForegroundWindow()
  if ($f -ne $h) { Write-Log "ABORTA: frente=$f, esperado=$h"; exit 3 }
}
function Get-Quadro($h, $w, $a) {
  $bmp = New-Object Drawing.Bitmap $w, $a, ([Drawing.Imaging.PixelFormat]::Format32bppArgb)
  $g = [Drawing.Graphics]::FromImage($bmp); $dc = $g.GetHdc()
  [void][W]::PrintWindow($h, $dc, 2); $g.ReleaseHdc($dc); $g.Dispose(); return $bmp
}
function Get-Tamanho($h) {
  $r = New-Object W+RECT; [void][W]::GetWindowRect($h, [ref]$r)
  return @((($r.R - $r.L) -band -2), (($r.B - $r.T) -band -2))
}
function Save-Foto($h, $titulo, $nomePng) {
  # Só a janela pelo título (PrintWindow flag 2), nunca a tela inteira.
  if (-not $nomePng -or $nomePng -notmatch '^[A-Za-z0-9_.-]+$') { Write-Log "ABORTA: nome do PNG '$nomePng' vazio ou com caractere especial"; exit 2 }
  $t = Get-Tamanho $h; $bmp = Get-Quadro $h $t[0] $t[1]
  $p = Join-Path $dir "$nomePng.png"
  if (Test-Path -LiteralPath $p) { $velho = "$nomePng-antes-" + (Get-Date -Format "yyyyMMdd-HHmmss") + ".png"; Rename-Item -LiteralPath $p -NewName $velho }
  $bmp.Save($p, [Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
  Write-Log "foto '$titulo' -> $p $($t[0])x$($t[1])"; return $p
}
function Read-Texto($p) {
  if (-not $p -or -not (Test-Path -LiteralPath $p)) { Write-Log "ABORTA: arquivo de texto '$p' não existe"; exit 2 }
  $t = [IO.File]::ReadAllText($p, $utf8)
  if (-not $t) { Write-Log "ABORTA: '$p' vazio"; exit 2 }
  return $t
}
function Get-Md5($t) {
  $m = [Security.Cryptography.MD5]::Create()
  $b = $m.ComputeHash($utf8.GetBytes($t))
  return (($b | ForEach-Object { $_.ToString("x2") }) -join "")
}
function Get-Md5Curto($t) { return (Get-Md5 $t).Substring(0, 8) }
# Cola $txt pela área de transferência só se a janela $h estiver na frente; limpa a área sempre.
function Send-Cola($h, $txt) {
  [Windows.Forms.Clipboard]::SetText($txt)
  try {
    if ([W]::GetForegroundWindow() -ne $h) { [Windows.Forms.Clipboard]::Clear(); Write-Log "ABORTA: janela alvo saiu da frente; nada colado"; exit 3 }
    [Windows.Forms.SendKeys]::SendWait("^v"); Start-Sleep -Milliseconds 600
  } finally { [Windows.Forms.Clipboard]::Clear() }
}
# Digita $txt letra a letra por SendInput Unicode (o SendKeys perde a "/" no ABNT2); Enter por SendKeys "~".
function Send-Texto($h, $txt, $comEnter) {
  Set-Frente $h
  foreach ($c in $txt.ToCharArray()) {
    if ([W]::GetForegroundWindow() -ne $h) { Write-Log "ABORTA no meio: janela saiu da frente"; exit 3 }
    if ([W]::Tecla($c) -ne 2) { Write-Log "ABORTA: SendInput falhou em '$c'"; exit 4 }; Start-Sleep -Milliseconds 45
  }
  if ($comEnter) {
    Start-Sleep -Milliseconds 300
    if ([W]::GetForegroundWindow() -ne $h) { Write-Log "ABORTA antes do Enter: janela saiu da frente"; exit 3 }
    [Windows.Forms.SendKeys]::SendWait("~")
  }
}

# --- estado (anota e retomada), persistido para sobreviver à parada ---
function Read-Estado {
  $e = @{ proximo = 0; parou = ""; anota = @{} }
  if (Test-Path -LiteralPath $estadoArq) {
    $j = [IO.File]::ReadAllText($estadoArq, $utf8) | ConvertFrom-Json
    $e.proximo = [int]$j.proximo; $e.parou = [string]$j.parou
    if ($j.anota) { foreach ($p in $j.anota.PSObject.Properties) { $e.anota[$p.Name] = [string]$p.Value } }
  }
  return $e
}
function Save-Estado($e) {
  if ($Seco) { return }
  $o = [ordered]@{ post = $post; proximo = $e.proximo; parou = $e.parou; anota = $e.anota; quando = (Get-Date -Format s) }
  [IO.File]::WriteAllText($estadoArq, ($o | ConvertTo-Json -Depth 4), $utf8)
}
function Get-Marcas($t) {
  return @([regex]::Matches([string]$t, '\{([A-Z][A-Z0-9_]*)\}') | ForEach-Object { $_.Groups[1].Value } | Select-Object -Unique)
}
function Expand-Texto($t, $an) {
  # {NOME} vira o valor anotado; marca sem valor aborta (nada se digita com a marca crua).
  $t = [string]$t
  foreach ($k in (Get-Marcas $t)) {
    if (-not $an.ContainsKey($k)) { Write-Log "ABORTA: falta {$k} (anota de passo anterior ou -Anota $k=...)"; exit 2 }
    $t = $t.Replace("{$k}", $an[$k])
  }
  return $t
}

# --- log do mintty (-l): "espera" e "anota" leem a saída do terminal por ele ---
function Get-LogTam {
  if (-not (Test-Path -LiteralPath $logTerm)) { return 0 }
  $fs = [IO.File]::Open($logTerm, 'Open', 'Read', 'ReadWrite'); try { return $fs.Length } finally { $fs.Close() }
}
function Read-LogDesde($ofs) {
  if (-not (Test-Path -LiteralPath $logTerm)) { return "" }
  $fs = [IO.File]::Open($logTerm, 'Open', 'Read', 'ReadWrite')
  try {
    $n = [int]($fs.Length - $ofs); if ($n -le 0) { return "" }
    [void]$fs.Seek($ofs, 'Begin'); $b = New-Object byte[] $n; $lid = 0
    while ($lid -lt $n) { $r = $fs.Read($b, $lid, $n - $lid); if ($r -le 0) { break }; $lid += $r }
    return [Text.Encoding]::UTF8.GetString($b, 0, $lid)
  } finally { $fs.Close() }
}
function Get-Limpo($s) {
  $s = [regex]::Replace($s, '\x1b\][^\x07\x1b]*(\x07|\x1b\\)', '')
  $s = [regex]::Replace($s, '\x1b\[[0-9;?<=>]*[ -/]*[@-~]', '')
  $s = [regex]::Replace($s, '\x1b[()#][0-9A-Za-z]|\x1b[=>78DEHMc]', '')
  return $s.Replace("`r", "")
}
# Espera o prompt voltar depois do comando; devolve a saída (sem a linha do eco do comando) ou $null.
function Wait-Prompt($ofs, $teto) {
  $pr = ([string]$cfg.terminal.prompt) + " $ "
  $sw = [Diagnostics.Stopwatch]::StartNew()
  do {
    $t = Get-Limpo (Read-LogDesde $ofs); $i = $t.IndexOf("`n")
    if ($i -ge 0) { $resto = $t.Substring($i + 1); $j = $resto.IndexOf($pr); if ($j -ge 0) { return $resto.Substring(0, $j) } }
    Start-Sleep -Milliseconds 250
  } while ($sw.Elapsed.TotalSeconds -lt $teto)
  return $null
}
function Wait-Uia($h, $txt, $teto) {
  Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
  $raiz = [Windows.Automation.AutomationElement]::FromHandle($h)
  $sw = [Diagnostics.Stopwatch]::StartNew()
  do {
    foreach ($e in $raiz.FindAll([Windows.Automation.TreeScope]::Descendants, [Windows.Automation.Condition]::TrueCondition)) {
      try { $n = $e.Current.Name } catch { continue }
      if ($n -and $n.Contains($txt)) { return $true }
    }
    Start-Sleep -Milliseconds 500
  } while ($sw.Elapsed.TotalSeconds -lt $teto)
  return $false
}

# --- regra dos cartões (regra_cartao do JSON) ---
function Split-Comando($c) {
  # Partes separadas por &&, ||, ;, | ou & fora de aspas; "2>&1" e "&>" não separam.
  $partes = New-Object Collections.ArrayList; $sb = New-Object Text.StringBuilder; $q = [char]0; $i = 0
  while ($i -lt $c.Length) {
    $ch = $c[$i]
    if ($q -ne [char]0) { [void]$sb.Append($ch); if ($ch -eq $q) { $q = [char]0 }; $i++; continue }
    if ($ch -eq [char]39 -or $ch -eq [char]34) { $q = $ch; [void]$sb.Append($ch); $i++; continue }
    $sep = $false
    if ($ch -eq ';' -or $ch -eq '|') { $sep = $true }
    elseif ($ch -eq '&') {
      $ant = if ($i -gt 0) { $c[$i - 1] } else { [char]0 }; $prox = if ($i + 1 -lt $c.Length) { $c[$i + 1] } else { [char]0 }
      if ($ant -ne '>' -and $prox -ne '>') { $sep = $true }
    }
    if ($sep) {
      [void]$partes.Add($sb.ToString().Trim()); [void]$sb.Clear()
      if ($i + 1 -lt $c.Length -and $c[$i + 1] -eq $ch) { $i += 2 } else { $i++ }
      continue
    }
    [void]$sb.Append($ch); $i++
  }
  [void]$partes.Add($sb.ToString().Trim())
  return ,@($partes | Where-Object { $_ })
}
# caminho absoluto (D:\..., D:/..., /d/..., ~/, $HOME) num argumento: fora da pasta = negar
$reCaminho = '(?i)(?<![\w.])(?:[a-z]:[\\/]|/[a-z]/|~/|\$HOME)[^\s''"|;&)]*'
function Test-Glob($txt, $pat) {
  $re = '^' + [regex]::Escape($pat).Replace('\*', '.*') + '$'
  return [regex]::IsMatch($txt, $re)
}
function Get-Formas($pasta) {
  # /d/demo/take-40 e d:/demo/take-40 (minúsculas, barra normal)
  $p = $pasta.ToLower().TrimEnd('/')
  $f = @($p); if ($p -match '^/([a-z])/(.*)$') { $f += ($Matches[1] + ":/" + $Matches[2]) }
  return $f
}
function Test-DentroPasta($caminho) {
  $c = $caminho.Replace('\', '/').ToLower().Trim([char]34, [char]39)
  foreach ($f in (Get-Formas ([string]$cfg.pasta))) { if ($c -eq $f -or $c.StartsWith($f + "/")) { return $true } }
  return $false
}
function Get-Relativo($caminho) {
  # caminho do Edit/Write relativo à pasta; $null = fora da pasta
  $c = $caminho.Replace('\', '/').Trim().Trim([char]34, [char]39)
  foreach ($f in (Get-Formas ([string]$cfg.pasta))) {
    if ($c.ToLower().StartsWith($f + "/")) { return $c.Substring($f.Length + 1) }
  }
  if ($c -match '^([A-Za-z]:/|/|~)') { return $null }
  if ($c.StartsWith("./")) { $c = $c.Substring(2) }
  return $c
}
function Test-Regra($cartao) {
  # Devolve @{ v = permitir | negar | sem-linha | conferir-status; linha = a entrada que decidiu }.
  $rg = $cfg.regra_cartao
  $m = [regex]::Match($cartao, '^\s*([A-Za-z_]+)\s*(?:\((.*)\))?\s*$', 'Singleline')
  if (-not $m.Success) { return @{ v = "sem-linha"; linha = "cartão fora do formato Ferramenta(argumento)" } }
  $ferr = $m.Groups[1].Value; $argc = $m.Groups[2].Value
  $permitir = @($rg.permitir | ForEach-Object { [string]$_ }); $negar = @($rg.negar | ForEach-Object { [string]$_ })
  if ($ferr -match '^(WebFetch|WebSearch)$') { return @{ v = "negar"; linha = "negar: rede" } }
  if ($ferr -match '^(Edit|Write|Read|NotebookEdit)$') {
    $rel = $null; if ($argc) { $rel = Get-Relativo $argc }
    if ($argc -and ($null -eq $rel -or $rel -match '(^|/)\.\.(/|$)')) { return @{ v = "negar"; linha = "negar: caminho fora da pasta" } }
    foreach ($n in $negar) {
      $mn = [regex]::Match($n, '^([A-Za-z_]+)\(!(.*)\)$')
      if ($mn.Success -and $mn.Groups[1].Value -eq $ferr) {
        # !a !b = qualquer caminho que não seja a nem b
        $exceto = @($mn.Groups[2].Value -split '\s+' | ForEach-Object { $_.TrimStart('!') } | Where-Object { $_ })
        if ($exceto -notcontains $rel) { return @{ v = "negar"; linha = "negar: $n" } }
      } elseif ($n -eq "$ferr($rel)" -or $n -eq $ferr) { return @{ v = "negar"; linha = "negar: $n" } }
    }
    foreach ($p in $permitir) { if ($p -eq $ferr -or $p -eq "$ferr($rel)") { return @{ v = "permitir"; linha = "permitir: $p" } } }
    return @{ v = "sem-linha"; linha = "nenhuma entrada para $ferr($rel)" }
  }
  if ($ferr -ne "Bash") {
    foreach ($cam in [regex]::Matches($argc, $reCaminho)) {
      if (-not (Test-DentroPasta $cam.Value)) { return @{ v = "negar"; linha = "negar: caminho fora da pasta ($($cam.Value))" } }
    }
    foreach ($n in $negar) { if ($n -eq $ferr) { return @{ v = "negar"; linha = "negar: $n" } } }
    foreach ($p in $permitir) { if ($p -eq $ferr -or (Test-Glob $cartao $p)) { return @{ v = "permitir"; linha = "permitir: $p" } } }
    return @{ v = "sem-linha"; linha = "nenhuma entrada para $ferr" }
  }
  # Bash: checagens do comando inteiro, depois cada parte (composto só se todas passam)
  $semAspas = [regex]::Replace($argc, '"[^"]*"|''[^'']*''', '""')
  if ($semAspas -match '(?i)\b(curl|wget|ssh|scp|nc|telnet|pip3?\s+install|npm|npx|Invoke-WebRequest|iwr)\b|https?://|\bgit\s+(push|pull|fetch|clone|remote)\b') { return @{ v = "negar"; linha = "negar: rede" } }
  $redir = $semAspas -replace '\d?>&\d', '' -replace '\d?>\s*/dev/null', ''
  if ($redir.Contains('>') -or $semAspas -match '(^|[\s|;&])tee\b') { return @{ v = "negar"; linha = "negar: python que grava arquivo / redirecionamento grava arquivo" } }
  foreach ($cam in [regex]::Matches($argc, $reCaminho)) {
    if (-not (Test-DentroPasta $cam.Value)) { return @{ v = "negar"; linha = "negar: caminho fora da pasta ($($cam.Value))" } }
  }
  if ($argc -match '(^|[\s/\\])\.\.([\s/\\]|$)') { return @{ v = "negar"; linha = "negar: caminho fora da pasta (..)" } }
  $pyProib = if ($rg.python_c_proibido) { [string]$rg.python_c_proibido } else { '(?i)open\s*\(|write|\bos\.|shutil|subprocess|pathlib|unlink|remove|mkdir|rmdir|rename|exec\s*\(|eval\s*\(|__import__|socket|urllib|requests' }
  $linhas = @(); $semLinha = $null
  foreach ($parte in (Split-Comando $argc)) {
    $p2 = $parte.Replace('\', '/')
    if ($parte -match '^python3?\s+-c\s' -and $parte -match $pyProib) { return @{ v = "negar"; linha = "negar: python que grava arquivo ($parte)" } }
    $achou = $null
    foreach ($n in $negar) {
      $mn = [regex]::Match($n, '^Bash\((.*)\)$')
      if ($mn.Success -and ((Test-Glob $parte $mn.Groups[1].Value) -or (Test-Glob $p2 $mn.Groups[1].Value))) { return @{ v = "negar"; linha = "negar: $n ($parte)" } }
    }
    if ($rg.git_add -and $parte -match '^git\s+add\s+(.+)$') {
      $alvos = @($Matches[1].Trim() -split '\s+')
      $arqs = @($rg.git_add.arquivos | ForEach-Object { [string]$_ }); $todos = @($rg.git_add.todos | ForEach-Object { [string]$_ })
      if (@($alvos | Where-Object { $arqs -notcontains $_ }).Count -eq 0) { $achou = "git_add.arquivos" }
      elseif ($alvos.Count -eq 1 -and $todos -contains $alvos[0]) {
        if (-not $StatusConferido) { return @{ v = "conferir-status"; linha = "git_add.todos ($parte): rodar git -C $($cfg.pasta) status --short fora da câmera e repetir com -StatusConferido" } }
        $achou = "git_add.todos (status conferido pela PKD)"
      }
    }
    if (-not $achou) {
      foreach ($p in $permitir) {
        $mp = [regex]::Match($p, '^Bash\((.*)\)$')
        if ($mp.Success -and ((Test-Glob $parte $mp.Groups[1].Value) -or (Test-Glob $p2 $mp.Groups[1].Value))) { $achou = $p; break }
      }
    }
    if ($achou) { $linhas += "permitir: $achou" } elseif (-not $semLinha) { $semLinha = $parte }
  }
  if ($semLinha) { return @{ v = "sem-linha"; linha = "parte sem entrada: $semLinha" } }
  return @{ v = "permitir"; linha = ($linhas -join " + ") }
}
function Get-CartaoTexto {
  if ($Cartao.StartsWith("@")) { return (Read-Texto $Cartao.Substring(1)).Trim() }
  return $Cartao
}

# --- UIA (mesma técnica do p10uia.ps1 de 20/12) ---
# 2 leituras: a UIA do Chromium só expõe os botões do cartão na 2ª. Nome exato tem preferência;
# sem exato, vale o que contém o nome (sem curinga: colchete no nome não vira padrão).
function Get-Uia($raiz, $tipos, $nome) {
  $r = @(); $ex = @()
  foreach ($i in 1..2) {
    if ($i -eq 2) { Start-Sleep -Milliseconds 400 }
    $todos = $raiz.FindAll([Windows.Automation.TreeScope]::Descendants, [Windows.Automation.Condition]::TrueCondition)
    $r = @(); $ex = @()
    foreach ($e in $todos) {
      try { $n = $e.Current.Name; $t = $e.Current.ControlType.ProgrammaticName } catch { continue }
      if ($t -notmatch $tipos -or -not $n) { continue }
      if ($n.IndexOf($nome, [StringComparison]::OrdinalIgnoreCase) -ge 0) { $r += $e; if ($n -eq $nome) { $ex += $e } }
    }
  }
  if ($ex.Count -eq 1) { return ,$ex }
  return ,$r
}
function Select-Um($lista, $nome) {
  if ($lista.Count -ne 1) {
    Write-Log "ABORTA: $($lista.Count) elementos com '$nome'"
    foreach ($e in $lista) { Write-Log ("  " + $e.Current.ControlType.ProgrammaticName + " | " + $e.Current.Name) }
    exit 6
  }
  return $lista[0]
}
function Test-Recusa($e) {
  $n = $e.Current.Name
  if ($n -match $proibido) { Write-Log "RECUSA por regra: '$n' (nada clicado)"; exit 5 }
}
function Test-CartaoNaTela($raiz, $cartao) {
  # O comando (ou o nome do arquivo) do -Cartao tem de aparecer na janela pela UIA antes do clique.
  $m = [regex]::Match($cartao, '^\s*([A-Za-z_]+)\s*(?:\((.*)\))?\s*$', 'Singleline')
  $argc = $m.Groups[2].Value; if (-not $argc) { return }
  $busca = $argc; if ($m.Groups[1].Value -match '^(Edit|Write|Read)$') { $busca = @($argc.Replace('\', '/') -split '/')[-1] }
  $alvo = ([regex]::Replace($busca, '\s+', ' ')).Trim()
  foreach ($i in 1..2) {
    if ($i -eq 2) { Start-Sleep -Milliseconds 400 }
    foreach ($e in $raiz.FindAll([Windows.Automation.TreeScope]::Descendants, [Windows.Automation.Condition]::TrueCondition)) {
      try { $n = $e.Current.Name } catch { continue }
      if ($n -and ([regex]::Replace($n, '\s+', ' ')).Contains($alvo)) { Write-Log "cartão na tela: '$alvo' ($($e.Current.ControlType.ProgrammaticName))"; return }
    }
  }
  Write-Log "ABORTA: '$alvo' não aparece na janela pela UIA; nada clicado"; exit 6
}
function Invoke-Clique($h, $e) {
  # Clique no centro do BoundingRectangle, só se o ponto é da janela alvo e ela está na frente.
  $r = $e.Current.BoundingRectangle
  if ($r.IsEmpty -or $r.Width -le 0 -or $r.Height -le 0) { Write-Log "ABORTA: '$($e.Current.Name)' sem retângulo"; exit 6 }
  $x = [int]($r.X + $r.Width / 2); $y = [int]($r.Y + $r.Height / 2)
  $pt = New-Object W+PT; $pt.X = $x; $pt.Y = $y
  $dono = [W]::GetAncestor([W]::WindowFromPoint($pt), 2)
  if ($dono -ne $h) { Write-Log "ABORTA: o ponto ($x,$y) é da janela $dono, não da alvo $h"; exit 3 }
  if ([W]::GetForegroundWindow() -ne $h) { Write-Log "ABORTA: janela alvo não está na frente; nada clicado"; exit 3 }
  [void][W]::SetCursorPos($x, $y); Start-Sleep -Milliseconds 150
  [W]::mouse_event(2, 0, 0, 0, [UIntPtr]::Zero); [W]::mouse_event(4, 0, 0, 0, [UIntPtr]::Zero)
  return "clique($x,$y)"
}
function Invoke-Padrao($e) {
  $p = $null
  if ($e.TryGetCurrentPattern([Windows.Automation.InvokePattern]::Pattern, [ref]$p)) { $p.Invoke(); return "Invoke" }
  if ($e.TryGetCurrentPattern([Windows.Automation.ExpandCollapsePattern]::Pattern, [ref]$p)) { $p.Expand(); return "Expand" }
  return $null
}
function Write-Cartao($e, $via) {
  $pai = ""; try { $pai = [Windows.Automation.TreeWalker]::ControlViewWalker.GetParent($e).Current.Name } catch {}
  Write-Log ("cartão: rótulo lido '{0}' ({1}); grupo '{2}'; comando ou arquivo '{3}'; opção clicada por {4}; linha do roteiro: {5}" -f $e.Current.Name, $e.Current.ControlType.ProgrammaticName, $pai, $script:cartaoTxt, $via, $Linha)
}
function Get-TituloApp($an) {
  if (-not $cfg.app -or -not $cfg.app.titulo) { Write-Log "ABORTA: JSON sem app.titulo"; exit 2 }
  return (Expand-Texto ([string]$cfg.app.titulo) $an)
}

switch ($Modo) {
  "terminal" {
    # rc sem escape de título no PS1: o título não muda. clear antes do T1. Saída gravada no log do
    # mintty (-l), que o modo passos lê para "espera" e "anota".
    if (-not $cfg) { Write-Host "ABORTA: falta -Passos"; exit 2 }
    $pasta = [string]$cfg.pasta; $prompt = [string]$cfg.terminal.prompt
    $linhas = if ($Rows -gt 0) { $Rows } else { [int]$cfg.terminal.rows }
    $colunas = if ($cfg.terminal.colunas) { [int]$cfg.terminal.colunas } else { 78 }
    if ($pasta -notmatch '^/[a-z]/[A-Za-z0-9_./-]+$') { Write-Log "ABORTA: pasta '$pasta' fora do formato /d/..."; exit 2 }
    if ($prompt -notmatch '^[A-Za-z0-9_.-]+$') { Write-Log "ABORTA: prompt '$prompt' com caractere especial"; exit 2 }
    if ($tituloTerm -notmatch '^[A-Za-z0-9_.-]+$') { Write-Log "ABORTA: título '$tituloTerm' com caractere especial"; exit 2 }
    $rc = Join-Path $dir "rc-$post.sh"
    $txt = "source /etc/profile`nexport LANG=pt_BR.UTF-8 LC_ALL=pt_BR.UTF-8 GIT_PAGER=cat`nPROMPT_COMMAND=`nPS1='\[\e[32m\]$prompt\[\e[0m\] `$ '`ncd '$pasta' || echo 'PASTA NAO EXISTE: $pasta'`nclear`n"
    [IO.File]::WriteAllText($rc, $txt, $utf8)
    if (Test-Path -LiteralPath $logTerm) {
      $velho = "terminal-$post-antes-" + (Get-Date -Format "yyyyMMdd-HHmmss") + ".log"
      Rename-Item -LiteralPath $logTerm -NewName $velho; Write-Log "log do terminal anterior renomeado para $velho"
    }
    $rcPosix = "/" + $rc.Substring(0, 1).ToLower() + $rc.Substring(2).Replace("\", "/")
    $logPosix = "/" + $logTerm.Substring(0, 1).ToLower() + $logTerm.Substring(2).Replace("\", "/")
    $mt = "C:\Program Files\Git\usr\bin\mintty.exe"
    $a = @("-t", $tituloTerm, "-l", $logPosix, "-o", "FontHeight=18", "-o", "Font=Consolas", "-o", "Columns=$colunas", "-o", "Rows=$linhas",
           "-o", "Locale=pt_BR", "-o", "Charset=UTF-8", "-o", "Scrollbar=none", "-e", "/usr/bin/bash", "--rcfile", $rcPosix, "-i")
    $p = Start-Process $mt -ArgumentList $a -PassThru; Write-Log "mintty pid $($p.Id), '$tituloTerm', pasta $pasta, $linhas linhas, log $logTerm"; $p.Id
  }
  "foto" {
    $nomePng = if ($Png) { $Png } else { $Arg }
    $h = Find-Janela $Titulo; Save-Foto $h $Titulo $nomePng
  }
  "gravar" {
    # Grava até existir <Arg>.stop ou até o teto -Segundos (padrão: teto_s do JSON + 120; o ffmpeg também
    # recebe -t): fecha o stdin e espera o ffmpeg, nunca Stop-Process (cortou ~15 s do mkv no 36).
    if (-not $Arg -or $Arg -notmatch '^[A-Za-z0-9_.-]+$') { Write-Log "ABORTA: -Arg (nome do mkv) vazio ou com caractere especial"; exit 2 }
    $h = Find-Janela $Titulo; $t = Get-Tamanho $h; $w = $t[0]; $a = $t[1]
    $saida = Join-Path $dir "$Arg.mkv"; $stop = Join-Path $dir "$Arg.stop"; Remove-Item $stop -ErrorAction SilentlyContinue
    if (Test-Path -LiteralPath $saida) {
      $velho = "$Arg-antes-" + (Get-Date -Format "yyyyMMdd-HHmmss") + ".mkv"
      Rename-Item -LiteralPath $saida -NewName $velho; Write-Log "mkv anterior renomeado para $velho"
    }
    $psi = New-Object Diagnostics.ProcessStartInfo (Get-Command ffmpeg).Source
    $psi.Arguments = "-hide_banner -loglevel error -y -f rawvideo -pix_fmt bgra -s ${w}x${a} -r $Fps -i - -t $Segundos -c:v libx264 -preset ultrafast -crf 8 -pix_fmt yuv444p `"$saida`""
    $psi.UseShellExecute = $false; $psi.RedirectStandardInput = $true
    $ff = [Diagnostics.Process]::Start($psi); $in = $ff.StandardInput.BaseStream
    $buf = New-Object byte[] ($w * $a * 4); $rect = New-Object Drawing.Rectangle 0, 0, $w, $a
    $maxq = $Segundos * $Fps
    $sw = [Diagnostics.Stopwatch]::StartNew(); $n = 0; $reais = 0; $motivo = "arquivo .stop"
    Write-Log "início '$Titulo' ${w}x${a} $Fps qps, teto $Segundos s -> $saida"
    while (-not (Test-Path $stop)) {
      if ($sw.Elapsed.TotalSeconds -ge $Segundos -or $n -ge $maxq) { $motivo = "teto de $Segundos s"; break }
      $bmp = Get-Quadro $h $w $a
      $bd = $bmp.LockBits($rect, [Drawing.Imaging.ImageLockMode]::ReadOnly, [Drawing.Imaging.PixelFormat]::Format32bppArgb)
      [Runtime.InteropServices.Marshal]::Copy($bd.Scan0, $buf, 0, $buf.Length); $bmp.UnlockBits($bd); $bmp.Dispose(); $reais++
      $alvo = [math]::Min([math]::Floor($sw.Elapsed.TotalSeconds * $Fps) + 1, $maxq)
      try { while ($n -lt $alvo) { $in.Write($buf, 0, $buf.Length); $n++ } }
      catch { $motivo = "ffmpeg fechou a entrada ($($_.Exception.Message))"; break }
      $prox = ($n / $Fps) - $sw.Elapsed.TotalSeconds
      if ($prox -gt 0) { Start-Sleep -Milliseconds ([int]($prox * 1000)) }
    }
    try { $in.Close() } catch {}
    $ff.WaitForExit()
    Write-Log ("fim '$Titulo' por {0}: {1:N1} s, {2} quadros no arquivo, {3} capturas reais ({4:N1} qps reais), ffmpeg saiu com {5}" -f $motivo, $sw.Elapsed.TotalSeconds, $n, $reais, ($reais / [math]::Max($sw.Elapsed.TotalSeconds, 0.001)), $ff.ExitCode)
  }
  "parar" {
    if (-not $Arg) { Write-Log "ABORTA: falta -Arg"; exit 2 }
    New-Item -ItemType File -Force (Join-Path $dir "$Arg.stop") | Out-Null; Write-Log "parar $Arg"
  }
  "digitar" {
    $h = Find-Janela $Titulo; Send-Texto $h $Arg $Enter
    Write-Log "digitado em '$Titulo'$(if ($SemToque) { ' (sem toque)' }): $Arg$(if ($Enter) { ' + Enter' })"
  }
  "colar" {
    # Cola o arquivo $Arg (UTF-8 sem BOM) por Ctrl+V; não envia (o envio é "tecla ~").
    $txt = Read-Texto $Arg
    $h = Find-Janela $Titulo; Set-Frente $h
    Send-Cola $h $txt
    Write-Log "colado $Arg ($($txt.Length) caracteres, md5 $(Get-Md5Curto $txt)) em '$Titulo'; área de transferência limpa"
  }
  "tecla" {
    if (-not $Arg) { Write-Log "ABORTA: falta -Arg"; exit 2 }
    $h = Find-Janela $Titulo; Set-Frente $h; [Windows.Forms.SendKeys]::SendWait($Arg); Write-Log "tecla '$Arg' em '$Titulo'"
  }
  "regra" {
    if (-not $cfg -or -not $cfg.regra_cartao) { Write-Host "ABORTA: falta -Passos com regra_cartao"; exit 2 }
    $c = Get-CartaoTexto; $r = Test-Regra $c
    Write-Log "regra: '$c' -> $($r.v) ($($r.linha))"; $r.v
  }
  "uia" {
    # Cartões do app. -Acao: listar | clicar (-Nome) | editar (-Nome do Edit, -Arg arquivo) | menu (-Nome do
    # MenuItem da seta "Mais opções de permissão"). Com regra_cartao no JSON, clicar uma opção de decisão
    # (Permitir..., Negar) exige -Cartao "Ferramenta(argumento)" (ou -Cartao @arquivo): o script avalia pela
    # regra e recusa clicar o que ela não sustenta; cartão sem linha = parar o take (código 7).
    if (-not $Titulo -and $cfg) { $Titulo = Get-TituloApp (Read-Estado).anota }
    if ($Nome -and $Nome -match $proibido) { Write-Log "RECUSA por regra: pedido '$Nome' (nada clicado)"; exit 5 }
    $script:cartaoTxt = ""
    $decisao = ""
    if ($Nome -match '(?i)^\s*(permitir|allow|aprovar|sim\b|yes\b)') { $decisao = "permitir" }
    elseif ($Nome -match '(?i)^\s*(negar|deny|recusar|rejeitar|n[ãa]o\b|no\b)') { $decisao = "negar" }
    if ($decisao -and $Acao -in @("clicar", "menu")) {
      if (-not $cfg -or -not $cfg.regra_cartao) { Write-Log "ABORTA: '$Nome' é decisão de cartão e falta -Passos com regra_cartao"; exit 2 }
      if (-not $Cartao) { Write-Log "ABORTA: '$Nome' é decisão de cartão: falta -Cartao 'Ferramenta(argumento)' lido pela UIA"; exit 2 }
      $script:cartaoTxt = Get-CartaoTexto
      $r = Test-Regra $script:cartaoTxt
      Write-Log "regra: '$($script:cartaoTxt)' -> $($r.v) ($($r.linha)); pedido: $decisao"
      if ($r.v -eq "conferir-status") { Write-Log "PARA: $($r.linha); nada clicado"; exit 7 }
      if ($r.v -eq "sem-linha") { Write-Log "PARAR O TAKE: cartão sem linha na regra; nada clicado"; exit 7 }
      if ($r.v -ne $decisao) { Write-Log "RECUSA por regra: o JSON diz $($r.v), pedido $decisao; nada clicado"; exit 5 }
      $Linha = (($Linha, "regra $($r.v): $($r.linha)") | Where-Object { $_ }) -join " | "
    }
    Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
    $h = Find-Janela $Titulo
    $raiz = [Windows.Automation.AutomationElement]::FromHandle($h)
    if ($script:cartaoTxt) { Test-CartaoNaTela $raiz $script:cartaoTxt }
    switch ($Acao) {
      "listar" {
        $l = Get-Uia $raiz "Button|RadioButton|ListItem|MenuItem|CheckBox|Edit|ComboBox|Text" ""
        foreach ($e in $l) { $n = $e.Current.Name; "{0} | {1}" -f $e.Current.ControlType.ProgrammaticName, $n.Substring(0, [Math]::Min(160, $n.Length)) }
        Write-Log "listados $($l.Count) elementos em '$Titulo'"
      }
      "clicar" {
        if (-not $Nome) { Write-Log "ABORTA: falta -Nome"; exit 2 }
        Set-Frente $h
        $a = Select-Um (Get-Uia $raiz "Button|RadioButton|ListItem|MenuItem|CheckBox" $Nome) $Nome
        Test-Recusa $a
        $via = Invoke-Clique $h $a; Write-Cartao $a $via
      }
      "editar" {
        if (-not $Nome) { Write-Log "ABORTA: falta -Nome do Edit (veja -Acao listar)"; exit 2 }
        $txt = Read-Texto $Arg
        Set-Frente $h
        $a = Select-Um (Get-Uia $raiz "Edit" $Nome) $Nome
        $a.SetFocus(); Start-Sleep -Milliseconds 300
        Send-Cola $h $txt
        if ([W]::GetForegroundWindow() -ne $h) { Write-Log "ABORTA: janela saiu da frente antes do Enter (texto colado, não enviado)"; exit 3 }
        [Windows.Forms.SendKeys]::SendWait("~")
        Write-Cartao $a "SetFocus + Ctrl+V ($Arg, md5 $(Get-Md5Curto $txt)) + Enter"
      }
      "menu" {
        if (-not $Nome) { Write-Log "ABORTA: falta -Nome do item do menu"; exit 2 }
        Set-Frente $h
        $seta = Select-Um (Get-Uia $raiz "Button|SplitButton|MenuItem" "Mais opções de permissão") "Mais opções de permissão"
        $v1 = Invoke-Padrao $seta
        if (-not $v1) { $v1 = Invoke-Clique $h $seta }
        Write-Log "seta '$($seta.Current.Name)' aberta por $v1"
        Start-Sleep -Milliseconds 600
        $itens = Get-Uia $raiz "MenuItem" $Nome
        if ($itens.Count -eq 0) {
          $cond = New-Object Windows.Automation.PropertyCondition -ArgumentList @([Windows.Automation.AutomationElement]::ProcessIdProperty, $raiz.Current.ProcessId)
          foreach ($top in [Windows.Automation.AutomationElement]::RootElement.FindAll([Windows.Automation.TreeScope]::Children, $cond)) {
            $itens += Get-Uia $top "MenuItem" $Nome
          }
        }
        $a = Select-Um $itens $Nome
        Test-Recusa $a
        $via = Invoke-Padrao $a
        if (-not $via) { $via = Invoke-Clique $h $a }
        Write-Cartao $a "$via (seta por $v1)"
      }
      default { Write-Log "ABORTA: -Acao '$Acao' (listar, clicar, editar, menu)"; exit 1 }
    }
  }
  "zoom-ler" {
    # Só leitura do windowControlsZoomFactor do app (antes do zoom e depois do Ctrl+0).
    $cfgApp = "C:\Users\Peter\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\config.json"
    $t = [IO.File]::ReadAllText($cfgApp, $utf8)
    $m = [regex]::Matches($t, '"windowControlsZoomFactor"\s*:\s*([-0-9.eE+]+|null)')
    if ($m.Count -ne 1) { Write-Log "ABORTA: $($m.Count) ocorrências de windowControlsZoomFactor em $cfgApp"; exit 2 }
    $z = $m[0].Groups[1].Value
    Write-Log "windowControlsZoomFactor = $z ($cfgApp)"; $z
  }
  "passos" {
    if (-not $cfg) { Write-Host "ABORTA: falta -Passos"; exit 2 }
    $lista = @($cfg.passos)
    # validação do JSON (também no -Seco)
    $ids = @{}; $prob = @()
    for ($i = 0; $i -lt $lista.Count; $i++) {
      $p = $lista[$i]; $id = [string]$p.id
      if (-not $id -or $id -notmatch '^[A-Za-z0-9_.-]+$') { $prob += "passo [$i] com id '$id' vazio ou com caractere especial" }
      elseif ($ids.ContainsKey($id)) { $prob += "id '$id' repetido ([$($ids[$id])] e [$i])" } else { $ids[$id] = $i }
      $okAcao = switch ([string]$p.onde) {
        "terminal" { [string]$p.acao -eq "digitar" -and $p.texto }
        "app" { [string]$p.acao -in @("colar", "foto", "gravar", "tecla") }
        "pkd" { $true }
        default { $false }
      }
      if (-not $okAcao) { $prob += "passo '$id': onde '$($p.onde)' com acao '$($p.acao)' inválido" }
      if ($p.foto -and [string]$p.foto -notmatch '^[A-Za-z0-9_.-]+$') { $prob += "passo '$id': foto '$($p.foto)' com caractere especial" }
      if ([string]$p.acao -eq "colar") {
        $c = $cfg.cola.([string]$p.cola)
        if (-not $c) { $prob += "passo '$id': cola '$($p.cola)' fora do JSON" }
        else {
          $arqC = Join-Path $cfgDir ([string]$c.arquivo)
          if (-not (Test-Path -LiteralPath $arqC)) { $prob += "passo '$id': $arqC não existe" }
          elseif (-not (Get-Md5 ([IO.File]::ReadAllText($arqC, $utf8))).StartsWith(([string]$c.md5).ToLower())) { $prob += "passo '$id': md5 de $arqC diferente do JSON" }
        }
      }
    }
    if ($prob.Count) { foreach ($x in $prob) { Write-Log "JSON: $x" }; exit 2 }
    $est = Read-Estado
    if ($Zerar -and -not $Seco) { Remove-Item -LiteralPath $estadoArq -ErrorAction SilentlyContinue; $est = Read-Estado; Write-Log "estado zerado" }
    foreach ($kv in $Anota) {
      $k, $v = $kv -split '=', 2
      if ($k -notmatch '^[A-Z][A-Z0-9_]*$' -or $null -eq $v) { Write-Log "ABORTA: -Anota '$kv' fora do formato NOME=valor"; exit 2 }
      $est.anota[$k] = $v; Write-Log "anota $k = $v (-Anota)"
    }
    Save-Estado $est
    $ini = $est.proximo
    if ($De) {
      if ($De.StartsWith("#")) { $ini = [int]$De.Substring(1) }
      elseif ($ids.ContainsKey($De)) { $ini = $ids[$De] }
      else { Write-Log "ABORTA: -De '$De' não existe; ids: $(($lista | ForEach-Object { $_.id }) -join ', ')"; exit 2 }
    }
    $tetoPasso = if ($cfg.teto_passo_s) { [int]$cfg.teto_passo_s } else { 30 }
    if ($Seco) {
      Write-Log ("SECO post {0} | pasta {1} | terminal '{2}' {3} linhas | app '{4}' | dir {5} | teto do take {6} s | {7} passos, início [{8}] | permitir {9}, negar {10} | anotado: {11}" -f $post, $cfg.pasta, $tituloTerm, $cfg.terminal.rows, $cfg.app.titulo, $dir, $tetoTake, $lista.Count, $ini, @($cfg.regra_cartao.permitir).Count, @($cfg.regra_cartao.negar).Count, (($est.anota.Keys | ForEach-Object { "$_=$($est.anota[$_])" }) -join ", "))
      $conhecidas = @{}; foreach ($k in $est.anota.Keys) { $conhecidas[$k] = 1 }
      for ($i = 0; $i -lt $ini; $i++) { if ($lista[$i].anota) { $conhecidas[[string]$lista[$i].anota] = 1 } }
    }
    for ($i = $ini; $i -lt $lista.Count; $i++) {
      $p = $lista[$i]; $id = [string]$p.id; $teto = if ($p.teto_s) { [int]$p.teto_s } else { $tetoPasso }
      $prox = if ($i + 1 -lt $lista.Count) { [string]$lista[$i + 1].id } else { "(fim)" }
      if ($p.onde -eq "pkd") {
        if ($Seco) { Write-Log "[$i] $id | PKD $($p.acao): $($p.nota)"; Write-Log "SECO: para aqui (1º pkd); retomar com -De $prox"; exit 0 }
        $est.proximo = $i + 1; $est.parou = $id; Save-Estado $est
        Write-Log "PKD $id ($($p.acao)): $($p.nota)"
        Write-Log "devolvido à PKD; retomar: -De $prox"
        Write-Host "PARADA-PKD $id PROXIMO $prox"
        exit 10
      }
      if ($Seco) {
        $txt = [string]$p.texto
        foreach ($k in (Get-Marcas ($txt + " " + [string]$cfg.app.titulo))) {
          if (-not $conhecidas.ContainsKey($k) -and ($p.onde -eq "terminal" -and $txt.Contains("{$k}") -or $p.onde -eq "app")) { Write-Log "SECO: {$k} sem anota anterior no passo '$id'"; exit 2 }
        }
        $d = switch ([string]$p.onde) {
          "terminal" { "terminal '$tituloTerm' digita: $txt$(if ($p.enter) { ' + Enter' })" }
          "app" { "app $($p.acao)$(if ($p.cola) { ' ' + $cfg.cola.([string]$p.cola).arquivo + ' (md5 conferido)' })$(if ($p.tecla) { ' ' + $p.tecla })$(if ($p.gravar) { ' ' + $p.gravar + '.mkv' })" }
        }
        $extra = @()
        if ($p.espera) { $extra += "espera '$($p.espera)' em $teto s" }
        if ($p.anota) { $extra += "anota {$($p.anota)}"; $conhecidas[[string]$p.anota] = 1 }
        if ($p.pausa_s) { $extra += "pausa $($p.pausa_s) s" }
        if ($p.foto) { $extra += "foto $($p.foto)" }
        if ($p.corte) { $extra += "corte" }
        Write-Log "[$i] $id | $d | $($extra -join ' | ')"
        continue
      }
      $est.proximo = $i; $est.parou = ""; Save-Estado $est
      if ($p.onde -eq "terminal") {
        $h = Find-Janela $tituloTerm
        $txt = Expand-Texto ([string]$p.texto) $est.anota
        if ($p.corte) { Write-Log "CORTE início $id" }
        $ofs = Get-LogTam
        Send-Texto $h $txt ([bool]$p.enter)
        Write-Log "[$i] $id digitado: $txt$(if ($p.enter) { ' + Enter' })"
        $saida = ""
        if ($p.enter) {
          $saida = Wait-Prompt $ofs $teto
          if ($null -eq $saida) { Write-Log "TRAVA $id`: o prompt não voltou em $teto s (log $logTerm)"; [void](Save-Foto $h $tituloTerm "trava-$id"); $est.parou = "trava-$id"; Save-Estado $est; Write-Host "TRAVA trava-$id"; exit 11 }
        }
        if ($p.espera -and -not $saida.Contains([string]$p.espera)) {
          Write-Log "TRAVA $id`: '$($p.espera)' não apareceu; saída: $($saida.Trim())"; [void](Save-Foto $h $tituloTerm "trava-$id")
          $est.parou = "trava-$id"; Save-Estado $est; Write-Host "TRAVA trava-$id"; exit 11
        }
        if ($p.espera) { Write-Log "visto '$($p.espera)'" }
        if ($p.anota) {
          $re = if ($p.anota_re) { [string]$p.anota_re } else { '\b[0-9a-f]{40}\b' }
          $ms = [regex]::Matches($saida, $re)
          if ($ms.Count -eq 0) { Write-Log "TRAVA $id`: nada casou /$re/ para {$($p.anota)}; saída: $($saida.Trim())"; [void](Save-Foto $h $tituloTerm "trava-$id"); $est.parou = "trava-$id"; Save-Estado $est; Write-Host "TRAVA trava-$id"; exit 11 }
          $est.anota[[string]$p.anota] = $ms[$ms.Count - 1].Value; Save-Estado $est
          Write-Log "anota $($p.anota) = $($ms[$ms.Count - 1].Value)"
        }
        if ($p.pausa_s) { Start-Sleep -Milliseconds ([int]([double]$p.pausa_s * 1000)) }
        if ($p.foto) { [void](Save-Foto $h $tituloTerm ([string]$p.foto)) }
        if ($p.corte) { Write-Log "CORTE fim $id" }
      } else {
        $tApp = Get-TituloApp $est.anota
        $h = Find-Janela $tApp
        switch ([string]$p.acao) {
          "colar" {
            $c = $cfg.cola.([string]$p.cola); $arqC = Join-Path $cfgDir ([string]$c.arquivo); $txt = Read-Texto $arqC
            Set-Frente $h; Send-Cola $h $txt
            Write-Log "[$i] $id colado $arqC (md5 $(Get-Md5Curto $txt)) em '$tApp'; área de transferência limpa"
          }
          "tecla" { Set-Frente $h; [Windows.Forms.SendKeys]::SendWait([string]$p.tecla); Write-Log "[$i] $id tecla '$($p.tecla)' em '$tApp'" }
          "gravar" {
            $g = [string]$p.gravar
            if ($g -notmatch '^[A-Za-z0-9_.-]+$') { Write-Log "ABORTA: gravar '$g'"; exit 2 }
            $argG = "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`" -Modo gravar -Passos `"$cfgPath`" -Titulo `"$tApp`" -Arg $g -Segundos $Segundos"
            $pg = Start-Process powershell.exe -ArgumentList $argG -WindowStyle Hidden -PassThru
            Start-Sleep -Seconds 2
            if ($pg.HasExited) { Write-Log "ABORTA: gravação de '$tApp' saiu logo (código $($pg.ExitCode)); veja $log"; exit 2 }
            Write-Log "[$i] $id gravação de '$tApp' em 2º plano, pid $($pg.Id), $g.mkv; parar com -Modo parar -Arg $g"
          }
          "foto" { }
        }
        if ($p.espera) {
          if (-not (Wait-Uia $h ([string]$p.espera) $teto)) {
            Write-Log "TRAVA $id`: '$($p.espera)' não apareceu na janela '$tApp' em $teto s"; [void](Save-Foto $h $tApp "trava-$id")
            $est.parou = "trava-$id"; Save-Estado $est; Write-Host "TRAVA trava-$id"; exit 11
          }
          Write-Log "visto '$($p.espera)' em '$tApp'"
        }
        if ($p.pausa_s) { Start-Sleep -Milliseconds ([int]([double]$p.pausa_s * 1000)) }
        if ($p.foto) { [void](Save-Foto $h $tApp ([string]$p.foto)) }
      }
    }
    if ($Seco) { Write-Log "SECO: fim da lista sem pkd"; exit 0 }
    $est.proximo = $lista.Count; $est.parou = "fim"; Save-Estado $est
    Write-Log "fim da lista de $post"
  }
  default { "Modos: terminal, foto, gravar, parar, digitar, colar, tecla, uia, zoom-ler, passos, regra"; exit 1 }
}
