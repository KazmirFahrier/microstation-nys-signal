Add-Type @"
using System; using System.Runtime.InteropServices;
public class W { [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h); [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c); }
"@
Get-Process msedge -EA 0 | ? { $_.MainWindowHandle -ne 0 } | % { [W]::ShowWindow($_.MainWindowHandle, 6) | Out-Null }
$p = Get-Process microstation -EA 0 | ? { $_.MainWindowHandle -ne 0 } | Select -First 1
if ($p) { [W]::ShowWindow($p.MainWindowHandle, 3) | Out-Null; [W]::SetForegroundWindow($p.MainWindowHandle) | Out-Null }
"$($p.MainWindowTitle)" | Out-File C:\Users\Public\MSTN\front.txt
