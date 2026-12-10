Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices;
public class WE {
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc f, IntPtr l);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint p);
}
"@
$out = New-Object System.Collections.Generic.List[string]
[WE]::EnumWindows({ param($h,$l) if ([WE]::IsWindowVisible($h)) { $sb = New-Object Text.StringBuilder 256; [WE]::GetWindowText($h,$sb,256) | Out-Null; $p=0; [WE]::GetWindowThreadProcessId($h,[ref]$p) | Out-Null; if ($sb.Length -gt 0) { $pn=(Get-Process -Id $p -EA 0).ProcessName; $out.Add("$pn | $($sb.ToString())") } }; $true }, [IntPtr]::Zero) | Out-Null
$out | Out-File C:\Users\Public\MSTN\wins.txt -Encoding ascii
