$total = 0; $ok = 0
Get-ChildItem "$PSScriptRoot\..\knowledge\frontier\decade" -Recurse -Filter *.md | ForEach-Object {
  $c = ([regex]::Matches((Get-Content $_.FullName -Raw), '[\u4e00-\u9fff]')).Count
  $total++
  if ($c -ge 2000) { $ok++ } else { "{0}`t{1}" -f $c, $_.FullName }
}
"----"
"total: $total  ge2000: $ok"
