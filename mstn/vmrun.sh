#!/bin/zsh
# helpers to drive MicroStation in the VM
U=/Applications/UTM.app/Contents/MacOS/utmctl; VM="Windows 11 AutoCAD"; H='C:\Users\Public\MSTN'
push() { $U file push "$VM" "$H\\$(basename $1)" < $1; }
pull() { $U file pull "$VM" "$1"; }
vexec() { $U exec "$VM" --cmd powershell.exe -NoProfile -Command "$1"; }
# mrun <dgn or -> <python file name in H>: open dgn in MicroStation, run script, wait for END in log $3
mrun() {
  printf '%s\npython load %s\\%s\n' "$1" "$H" "$2" > /tmp/mrun_$$.txt
  $U file push "$VM" "$H\\mrun.txt" < /tmp/mrun_$$.txt
  vexec "Remove-Item '$H\\$3' -EA 0" >/dev/null 2>&1
  $U exec "$VM" --cmd "$H\\run_as_a.bat" MSTNRun "$H\\mrun.ps1" >/dev/null
  for i in $(seq 1 120); do sleep 4; pull "$H\\$3" 2>/dev/null | grep -q '^END' && break; done
  pull "$H\\$3" 2>/dev/null
}
fresh() { vexec "Get-Process microstation -EA 0 | Stop-Process -Force; Start-Sleep 3; Copy-Item 'C:\\Program Files\\Bentley\\MicroStation 2026\\MicroStation\\Default\\Seed\\seed2d.dgn' 'C:\\Users\\a\\Documents\\NYS-Signal\\dgn\\$1.dgn' -Force"; }
shot() { vexec "Remove-Item $H\\shot.png -EA 0" >/dev/null; $U exec "$VM" --cmd "$H\\run_as_a.bat" MSTNShot "$H\\shot.ps1" >/dev/null; for i in $(seq 1 20); do sleep 2; pull "$H\\shot.png" > $1 2>/dev/null && [ -s $1 ] && break; done; sleep 2; pull "$H\\shot.png" > $1; }
keyin() { { printf -- '-\n'; printf '%s\n' "$@"; } > /tmp/k_$$.txt; $U file push "$VM" "$H\\mrun.txt" < /tmp/k_$$.txt; $U exec "$VM" --cmd "$H\\run_as_a.bat" MSTNRun "$H\\mrun.ps1" >/dev/null; sleep 6; }
tagpass() { printf '{"range":[%s,%s]}' $1 $2 > tagjob.json; push tagjob.json; printf -- '-\npython load %s\\tag_all.py\n' "$H" > /tmp/m.txt; $U file push "$VM" "$H\\mrun.txt" < /tmp/m.txt; vexec "Remove-Item $H\\tag.log -EA 0" >/dev/null 2>&1; $U exec "$VM" --cmd "$H\\run_as_a.bat" MSTNRun "$H\\mrun.ps1" >/dev/null; for i in $(seq 1 150); do sleep 3; pull "$H\\tag.log" 2>/dev/null | grep -q '^END' && break; done; pull "$H\\tag.log" | tail -2; }
design() { fresh $1 >/dev/null 2>&1; printf '{"json": "C:\\\\Users\\\\Public\\\\MSTN\\\\%s.json", "model": "%s", "refs": ["C:\\\\Users\\\\a\\\\Documents\\\\NYS-Signal\\\\dgn\\\\basemap.dgn"]}' $1 "$2" > job.json; push job.json; mrun "C:\\Users\\a\\Documents\\NYS-Signal\\dgn\\$1.dgn" build_design.py build.log | grep -v "^level"; tagpass 0 999; }
# printall: print every sheet model of the open sheets file to PDF (ANSI D, 1:1) and pull them to ../pdf
printall() {
  local P='C:\Users\a\Documents\NYS-Signal\pdf' k=() n
  vexec "Remove-Item '$P\\*.pdf' -EA 0" >/dev/null 2>&1
  while IFS= read -r n; do
    k+=("model active \"$n\"" 'print driver pdf.pltcfg' 'print boundary fit master' 'print papername ANSI D' 'print maximize' "print execute $P\\${n// /_}.pdf")
  done < <(python3 -c "import json; [print(s['name']) for s in json.load(open('json/sheets.json'))['sheets']]")
  { printf '%s\n' 'C:\Users\a\Documents\NYS-Signal\dgn\NY990_CR47_Sheets.dgn'; printf '%s\n' "${k[@]}"; } > /tmp/pa_$$.txt
  $U file push "$VM" "$H\\mrun.txt" < /tmp/pa_$$.txt
  $U exec "$VM" --cmd "$H\\run_as_a.bat" MSTNRun "$H\\mrun.ps1" >/dev/null
  for i in $(seq 1 60); do sleep 5; c=$(vexec "(Get-ChildItem '$P\\*.pdf' -EA 0).Count"); [ "${c//[^0-9]/}" = "9" ] && break; done
  sleep 10; mkdir -p ../pdf/sheets
  python3 -c "import json; [print(s['name']) for s in json.load(open('json/sheets.json'))['sheets']]" | while IFS= read -r n; do pull "$P\\${n// /_}.pdf" > "../pdf/sheets/${n// /_}.pdf"; done
  ls -l ../pdf/sheets
}
