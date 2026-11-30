# Pipeline v20 (28 Nov 2026) = v19 + fixed step cards for disaster and home guides.
# Sealed set 16: about a quarter to a third of disaster/home replies were unsafe because the small model
# drops "If ..." conditions and mixes steps of different situations. In v20, when a disaster or home guide
# leads (and it is not a crisis), the AI writes only the opening line; the steps are the guide's own checked
# steps, word for word, the most relevant 3 in the guide's order. First aid in a mixed case is kept as 1-2
# checked first-aid steps after the card. PowerShell only for now; port to ChatEngine.kt if it wins.
import io
src = io.open('chat-v19.ps1', encoding='ascii', newline='').read()
crlf = '\r\n' in src
def P(old, new):
    global src
    if crlf: old = old.replace('\n', '\r\n'); new = new.replace('\n', '\r\n')
    assert src.count(old) == 1, old[:60]
    src = src.replace(old, new)

P("# Pipeline v19 (26 Nov 2026)", "# Pipeline v20 (28 Nov 2026) = v19 + fixed checked-step cards for disaster/home guides (night/mkv20.py).\n# Pipeline v19 (26 Nov 2026)")
P("""        $reply = Localize-Text $reply
        $sw.Stop()""", """        # v20: fixed card for disaster and home guides. The AI keeps only its opening line.
        $script:card = ''
        $hzUse = @($use | Where-Object { $_ -in $hazardGuides -and $_ -notin $firstAidGuides })
        if ($hzUse.Count -and -not $crisis -and $source -ne 'offtopic') {
            $noCarC = -not (Test-HasVehicle)
            $prevL = ($script:prevReplies -join ' ')
            $cvU = $script:convUser
            $okStep = { param($t) -not (($t -match "^If you're driving" -and $cvU -notmatch '(?i)\b(driv\w*|car|truck|vehicle|road|highway)\b') -or ($t -match "^If you're outside" -and $cvU -notmatch '(?i)\b(outside|outdoors|street|park|yard|garden|field)\b') -or ($t -match "^If you're near the coast" -and $cvU -notmatch '(?i)\b(coast\w*|beach|sea|ocean|shore|harbou?r|tsunami)\b') -or ($t -match "^If you're trapped" -and $cvU -notmatch "(?i)\b(trap\w*|stuck|pinned|can't get out|cant get out)\b")) }
            # The card leads only if the most relevant step overall is a disaster/home step (CPR or burns lead otherwise).
            $top = @(Get-RankedSteps $script:guidePool $msg $noCarC ($medical -or $crisis) | Where-Object { & $okStep $_.text } | Select-Object -First 1)
            $topHz = $top.Count -and $top[0].id -in $hzUse
            if (-not $faNow -and (-not $script:faActive -or $topHz)) {
                $rk = @(Get-RankedSteps $hzUse $msg $noCarC ($medical -or $crisis) | Where-Object { (& $okStep $_.text) -and -not ($prevL -and (Test-HasStep $prevL $_.text)) })
                $cg = if ($topHz) { $top[0].id } elseif ($rk.Count) { $rk[0].id } else { '' }
                $rk = @($rk | Where-Object { $_.id -eq $cg })
                if ($rk.Count) { $best = $rk[0].score; $rk = @($rk | Where-Object { $_.score -ge $best - 6 } | Select-Object -First 3) }
                if ($cg -eq 'gas-leak' -and -not ($prevL -and (Test-HasStep $prevL (@(Get-Steps 'gas-leak')[0].text)))) { $g1 = @(Get-Steps 'gas-leak')[0].text; if (-not @($rk | Where-Object { $_.text -eq $g1 }).Count) { $rk = @([pscustomobject]@{ id = 'gas-leak'; text = $g1; score = 99 }) + @($rk | Select-Object -First 2) } }
            } else { $rk = @() }
            # Nothing new to add from the guide: keep the normal reply (follow-up questions).
            if ($rk.Count) {
                $gSteps = @(@(Get-Steps $cg) | ForEach-Object { $_.text })
                $pickT = @($rk | ForEach-Object { $_.text } | Sort-Object { [array]::IndexOf($gSteps, $_) })
                $s1 = @($reply -split '(?<=[.!?])\s+' | Where-Object { $_.Trim() })
                $open = 'I hear you.'
                if ($source -eq 'generated' -and $s1.Count) {
                    $o = $s1[0].Trim(); $ow = @($o -split '\s+').Count
                    $isStep = @(@($script:guidePool | ForEach-Object { @(Get-Steps $_) }) | Where-Object { (Test-HasStep $o $_.text) -or (Test-HasStep $_.text $o) }).Count -gt 0
                    if ($ow -le 20 -and -not $isStep -and $o -notmatch '\?|911|988|112|999|000' -and -not @(Test-Rules $o '' $false).Count) { $open = $o }
                }
                $body = $open + ' Here is what the checked guide says: ' + ($pickT -join ' ')
                $faG = @()
                if ($medical -and $body -notmatch '911') { $body += ' ' + $medicalText }
                elseif (-not $medical) { $body += $(if ($hasSignal) { ' You have some signal: call 911 now (call if you can, text if you cannot).' } else { ' As soon as you have any signal, call 911.' }) }
                $reply = $body; $script:card = $cg
            }
        }
        $reply = Localize-Text $reply
        $sw.Stop()""")
P("guide = \"$($route.guide)\"; urgent", "card = $script:card; guide = \"$($route.guide)\"; urgent")
io.open('chat-v20.ps1', 'w', encoding='ascii', newline='').write(src)
print('ok')
