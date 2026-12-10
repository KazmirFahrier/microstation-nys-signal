# Reads C:\Users\Public\MSTN\mrun.txt: line1 = dgn to open (or "-" to keep current), rest = key-ins
$log='C:\Users\Public\MSTN\mrun.log'
Set-Content $log "start $(Get-Date -f s)"
$lines = Get-Content 'C:\Users\Public\MSTN\mrun.txt' | ? { $_.Trim() }
$dgn = $lines[0]
try {
  if ($dgn -ne '-') {
    Get-Process microstation -EA 0 | Stop-Process -Force
    Start-Sleep 3
    Start-Process 'C:\Program Files\Bentley\MicroStation 2026\MicroStation\microstation.exe' ('"' + $dgn + '"')
    $ms = $null
    for ($i=0; $i -lt 150; $i++) {
      Start-Sleep 2
      try { $ms = [Runtime.InteropServices.Marshal]::GetActiveObject('MicroStationDGN.Application'); $n = $ms.ActiveDesignFile.FullName; if ($n) { break } } catch { $ms = $null }
    }
    Add-Content $log "waited $($i*2)s"
    Start-Sleep 10
  } else { $ms = [Runtime.InteropServices.Marshal]::GetActiveObject('MicroStationDGN.Application') }
  Add-Content $log "app ready: $($ms.ActiveDesignFile.FullName)"
  foreach ($k in $lines[1..($lines.Count-1)]) { $ms.CadInputQueue.SendKeyin($k); Add-Content $log "sent: $k" }
} catch { Add-Content $log "ERR: $_" }
Add-Content $log "done"
