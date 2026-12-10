Add-Type @"
using System; using System.Runtime.InteropServices;
public class WK {
  [DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, int dx, int dy, uint d, UIntPtr e);
}
"@
[WK]::SetThreadExecutionState(0x80000003) | Out-Null
[WK]::mouse_event(0x0001, 1, 0, 0, [UIntPtr]::Zero)
Start-Sleep -Milliseconds 200
[WK]::mouse_event(0x0001, -1, 0, 0, [UIntPtr]::Zero)
"woke $(Get-Date -f s)" | Out-File C:\Users\Public\MSTN\wake.txt
