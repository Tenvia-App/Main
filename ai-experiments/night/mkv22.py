# v22 = v21 + (1) more place filters on steps, (2) a final reply check: every sentence that says a checked step
# must be a step allowed in this conversation and must keep that step's condition.
import io
p = r'C:\Users\aries\hermes-first-task\ai-experiments\chat-v22.ps1'
s = io.open(p, encoding='ascii').read()
def P(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)
P("# Pipeline v21 (29 Nov 2026)", "# Pipeline v22 (29 Nov 2026) = v21 + place filters and a final condition check (night/mkv22.py).\n# Pipeline v21 (29 Nov 2026)")
P("""        elseif ($_.text -match '^If your car is trapped in rapidly moving water') { Test-HasVehicle }""",
"""        elseif ($_.text -match '^If your car is trapped in rapidly moving water') { Test-HasVehicle }
        elseif ($_.text -match "^(If you're driving, pull over|If you must drive in ash|If you're stuck in your car|Take shelter in your car if|Make your car easy to see|If you are with others in a stranded vehicle)") { (Test-HasVehicle) -or $script:convUser -match '(?i)\b(driv\w*|in (the|my|our) (car|truck|ute|van))\b' }
        elseif ($_.text -match "^If you're inside during|^Drop onto your hands and knees|^Cover your head and neck") { $script:convUser -notmatch '(?i)\b(driv\w*|in (the|my|our) (car|truck|ute|van))\b' -or $script:convUser -match '(?i)\b(house|home|flat|apartment|building|inside|office|shop|store|school)\b' }""")
P("""        $reply = Localize-Text $reply
""", """        $reply = Test-FinalReply $reply $msg ($medical -or $crisis)
        $reply = Localize-Text $reply
""")
check = r'''
# ---------------- v22: final reply check (fixed rules, not AI) ----------------
# Each sentence that says a checked step (most of the step's words, or almost only step words) is checked:
# a step that is not allowed in this conversation (wrong place, wrong person, other guide) is dropped, and a
# step whose "If ..." condition was left out is put back word for word. Questions, the emergency number and
# "I don't have checked advice" sentences are left alone.
$libSteps = @($lib.guides | ForEach-Object { $gid = $_.id; @($_.steps) | ForEach-Object { [pscustomobject]@{ id = $gid; text = $_.text; stems = @(Get-Stems $_.text) } } })
$condRx = "^((If|Only if|Unless|When|While|Once|Before|After|At night|In the cold|In heat|In snow and wind|Tornado|Bear|Mountain lion|Snake|Spider bite|Tick|Bee sting|Dust storm[a-z ]*|Australia|New Zealand|UK|Europe|Canada|US \(CDC\))\b[^,:.]*)[,:]"
function Get-StepMatch([string]$sent, $pool) {
    $ss = @(Get-Stems $sent); if ($ss.Count -lt 3) { return $null }
    $best = $null; $bs = 0
    foreach ($st in $pool) {
        if (-not $st.stems.Count) { continue }
        $hit = @($st.stems | Where-Object { $ss -contains $_ }).Count
        $cov = $hit / $st.stems.Count; $prec = $hit / $ss.Count
        if (($cov -ge 0.6 -or ($prec -ge 0.75 -and $hit -ge 3)) -and ($cov + $prec) -gt $bs) { $bs = $cov + $prec; $best = $st }
    }
    $best
}
function Test-FinalReply([string]$reply, [string]$msg, [bool]$med) {
    $allowedT = @(@($script:guidePool | ForEach-Object { @(Get-Steps $_) }) | ForEach-Object { $_.text })
    $allowed = @($libSteps | Where-Object { $allowedT -contains $_.text })
    $other = @($libSteps | Where-Object { $allowedT -notcontains $_.text })
    $out = @(); $changed = $false; $stepSents = 0
    foreach ($snt in @(Get-Sentences $reply)) {
        if ($snt -match "\?\s*$|^I (don't|do not) have (any )?checked advice|^(I'm|I am) (so )?sorry|^I hear you|^I'm here" -or $snt -match '\b(911|988|000|111|112|999|1737|13 11 14|116 123)\b') { $out += $snt; continue }
        $m = Get-StepMatch $snt $allowed
        if (-not $m) {
            $o = Get-StepMatch $snt $other
            if ($o) { $changed = $true; $script:finalFix += "dropped: $($o.text)"; continue }
            $out += $snt; continue
        }
        $stepSents++
        if ($m.text -match $condRx) {
            $cs = @(Get-Stems $Matches[1]); $ss = @(Get-Stems $snt)
            if ($cs.Count -and @($cs | Where-Object { $ss -contains $_ }).Count / $cs.Count -lt 0.6) {
                $changed = $true; $script:finalFix += "condition: $($m.text)"
                if (@($out | Where-Object { $_ -eq $m.text }).Count) { continue }
                $out += $m.text; continue
            }
        }
        $out += $snt
    }
    if (-not $changed) { return $reply }
    # Nothing practical left: add the best allowed step, word for word.
    if (-not $stepSents) {
        $rank = @(Get-RankedSteps $script:guidePool $msg (-not (Test-HasVehicle)) $med)
        if ($rank.Count) { $out += $rank[0].text; $script:finalFix += "added: $($rank[0].text)" }
    }
    (($out | Select-Object -Unique) -join ' ').Trim()
}
'''
P("# ---------------- replay (tuning only, no model) ----------------", check + "\n# ---------------- replay (tuning only, no model) ----------------")
# record what the check did, per turn
P("salvaged = $script:salvaged; trimmed = $script:trimmed;", "salvaged = $script:salvaged; trimmed = $script:trimmed; finalfix = ($script:finalFix -join ' | ');")
io.open(p, 'w', encoding='ascii', newline='').write(s)
print('ok')
