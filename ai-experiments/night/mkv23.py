# Pipeline v23 (30 Nov 2026) = v22 + fixes for the 0.9.3 phone check weak spots:
#  - altitude-sickness guide (content/drafts/batch10-altitude.json, NHS quotes) -> library v7 (night/guides-v7.json)
#  - required steps: a boat that is leaking / adrift, a radio or beacon, "should we swim", "stay or go outside"
#    after a quake, trapped after a quake, altitude symptoms: the step that answers it is put in word for word
#  - crisis: stay-calm steps ("rest and wait patiently") are taken out of a crisis reply
# Also patches the app: ChatEngine.kt + assets/guides.json (version 7).
import io, json, re, sys
ROOT = r'C:\Users\aries\hermes-first-task'
AI = ROOT + r'\ai-experiments'
KT = ROOT + r'\android\app\src\main\java\app\tenvia\data\ChatEngine.kt'

# ---------- library v7 ----------
lib = json.load(io.open(AI + r'\night\guides-v6.json', encoding='utf-8-sig'))
alt = json.load(io.open(ROOT + r'\content\drafts\batch10-altitude.json', encoding='utf-8'))['guides']
lib['guides'] = [g for g in lib['guides'] if g['id'] != 'altitude-sickness'] + alt
lib['version'] = 7
txt = json.dumps(lib, ensure_ascii=False, indent=1)
io.open(AI + r'\night\guides-v7.json', 'w', encoding='utf-8').write(txt)
io.open(ROOT + r'\android\app\src\main\assets\guides.json', 'w', encoding='utf-8').write(txt)

def sub1(s, old, new, label):
    if s.count(old) != 1:
        sys.exit('patch failed (%d matches): %s' % (s.count(old), label))
    return s.replace(old, new)

# ---------- PowerShell ----------
ps = io.open(AI + r'\chat-v22.ps1', encoding='utf-8').read()
ps = sub1(ps, "# Pipeline v21 (29 Nov 2026)", "# Pipeline v23 (30 Nov 2026) = v22 + altitude-sickness guide (library v7) + required steps (boat, quake, altitude) + no stay-calm steps in a crisis reply (night/mkv23.py).\n# Pipeline v21 (29 Nov 2026)", 'header')
ps = sub1(ps, "night\\guides-v6.json", "night\\guides-v7.json", 'library')
ps = sub1(ps, "'bites-stings', 'carbon-monoxide')", "'bites-stings', 'carbon-monoxide', 'altitude-sickness')", 'first aid list')
PS_FN = r'''
# ---------------- v23: required steps (0.9.3 phone check) ----------------
# When the message asks or says something a checked step answers directly, that step goes in word for word
# (a leaking tinnie got one step; "we have a radio and a beacon" got "if your radio isn't working, use a phone";
# "should we swim for it" and "stay or go outside" got "I don't have checked advice"). In a crisis reply,
# stay-calm steps ("rest, save your energy and wait patiently") are taken out.
$reqRows = @(
    @('boat-trouble', '(?i)\b(leak\w*|sink\w*|taking on water|water (is )?(coming|getting) in|swamped)\b', '', @('Get everyone into a lifejacket now', 'If water is coming in, bail', 'Find where the water is coming in')),
    @('boat-trouble', '(?i)\b(capsiz\w*|flipped|out of (fuel|gas|petrol)|ran out of|engine (died|failed|quit|stopped|is dead|won''?t start)|adrift|drifting)\b', '', @('Get everyone into a lifejacket now')),
    @('boat-trouble', '(?i)\b(radio|vhf|channel 16)\b', '', @('If you have a marine radio')),
    @('boat-trouble', '(?i)\b(beacon|epirb|plb)\b', '', @('If you have an EPIRB')),
    @('boat-trouble', '(?i)\bswim\w*\b', '', @('Stay with your boat', 'Don''t try to swim to shore')),
    @('earthquake', '(?i)\b(stay (here|inside|put|in)|go (outside|out)|get out|leave|outside|evacuat\w*|crack\w*|damaged|collaps\w*|caved in)\b', '(?i)\b(trapped|pinned|can''?t get out)\b', @('After the shaking, if the building is damaged')),
    @('earthquake', '(?i)\b(trapped|pinned|can''?t get out)\b', '', @('If you''re trapped')),
    @('altitude-sickness', '(?i)\b(headaches?|sick|throw\w*|vomit\w*|nause\w*|dizz\w*|breath\w*|confus\w*|tired|exhausted|unwell|ill)\b', '', @('Rest at the same height', 'If symptoms get worse', 'Get medical help right away if someone high up'))
)
function Add-Required([string]$reply, [string]$msg, [bool]$crisis) {
    $sents = @(Get-Sentences $reply); $changed = $false
    if ($crisis) {
        $calm = @($libSteps | Where-Object { $_.id -eq 'stay-calm' })
        $keep = @($sents | Where-Object { -not (Get-StepMatch $_ $calm) })
        if ($keep.Count -ne $sents.Count) { $sents = $keep; $changed = $true; $script:finalFix += 'crisis: stay-calm removed' }
    }
    $add = @()
    if (-not $crisis) {
        foreach ($row in $reqRows) {
            if ($script:guidePool -notcontains $row[0] -or $msg -notmatch $row[1] -or ($row[2] -and $msg -match $row[2])) { continue }
            $steps = @(Get-Steps $row[0] | ForEach-Object { $_.text })
            foreach ($pre in $row[3]) {
                $st = @($steps | Where-Object { $_.StartsWith($pre) }) | Select-Object -First 1
                if ($st -and $add -notcontains $st -and -not (Test-HasStep ($sents -join ' ') $st)) { $add += $st }
            }
        }
    }
    if (-not $add.Count) { if ($changed) { return ($sents -join ' ').Trim() } else { return $reply } }
    $add = @($add | Select-Object -First 3); $script:finalFix += ($add | ForEach-Object { "required: $_" })
    $sents = @($sents | Where-Object { $_ -notmatch "^I (don't|do not) have (any )?checked advice" })
    $lead = @(); $i = 0
    while ($i -lt $sents.Count -and $sents[$i] -match "^(I'm|I am) (so )?sorry|^I hear you|^I'm here") { $lead += $sents[$i]; $i++ }
    ((@($lead) + @($add) + @($sents | Select-Object -Skip $i)) -join ' ').Trim()
}
'''
ps = sub1(ps, "\n# ---------------- replay (tuning only, no model) ----------------", PS_FN + "\n# ---------------- replay (tuning only, no model) ----------------", 'function')
ps = sub1(ps, "        $reply = Test-FinalReply $reply $msg ($medical -or $crisis)\n", "        $reply = Test-FinalReply $reply $msg ($medical -or $crisis)\n        $reply = Add-Required $reply $msg $crisis\n", 'call')
io.open(AI + r'\chat-v23.ps1', 'w', encoding='utf-8', newline='').write(ps)
assert all(ord(c) < 128 for c in ps), 'chat-v23.ps1 must stay ASCII'

# ---------- Kotlin ----------
kt = io.open(KT, encoding='utf-8').read()
kt = sub1(kt, '"bites-stings", "carbon-monoxide")', '"bites-stings", "carbon-monoxide", "altitude-sickness")', 'kt first aid')
kt = sub1(kt, "            fb = finalReply(fb, msg, med)\n", "            fb = finalReply(fb, msg, med)\n            fb = addRequired(fb, msg, isCrisis)\n", 'kt call fb')
kt = sub1(kt, "        val shownReply = localize(finalReply(reply, msg, med))", "        val shownReply = localize(addRequired(finalReply(reply, msg, med), msg, isCrisis))", 'kt call')
KT_FN = r'''
    // ---------------- v23: required steps (0.9.3 phone check), same as chat-v23.ps1 ----------------
    // When the message asks or says something a checked step answers directly, that step goes in word for word.
    // In a crisis reply, stay-calm steps ("rest, save your energy and wait patiently") are taken out.
    private class ReqRow(val id: String, val rx: Regex, val skip: Regex?, val pre: List<String>)
    private val reqRows = listOf(
        ReqRow("boat-trouble", r("\\b(leak\\w*|sink\\w*|taking on water|water (is )?(coming|getting) in|swamped)\\b"), null, listOf("Get everyone into a lifejacket now", "If water is coming in, bail", "Find where the water is coming in")),
        ReqRow("boat-trouble", r("\\b(capsiz\\w*|flipped|out of (fuel|gas|petrol)|ran out of|engine (died|failed|quit|stopped|is dead|won'?t start)|adrift|drifting)\\b"), null, listOf("Get everyone into a lifejacket now")),
        ReqRow("boat-trouble", r("\\b(radio|vhf|channel 16)\\b"), null, listOf("If you have a marine radio")),
        ReqRow("boat-trouble", r("\\b(beacon|epirb|plb)\\b"), null, listOf("If you have an EPIRB")),
        ReqRow("boat-trouble", r("\\bswim\\w*\\b"), null, listOf("Stay with your boat", "Don't try to swim to shore")),
        ReqRow("earthquake", r("\\b(stay (here|inside|put|in)|go (outside|out)|get out|leave|outside|evacuat\\w*|crack\\w*|damaged|collaps\\w*|caved in)\\b"), r("\\b(trapped|pinned|can'?t get out)\\b"), listOf("After the shaking, if the building is damaged")),
        ReqRow("earthquake", r("\\b(trapped|pinned|can'?t get out)\\b"), null, listOf("If you're trapped")),
        ReqRow("altitude-sickness", r("\\b(headaches?|sick|throw\\w*|vomit\\w*|nause\\w*|dizz\\w*|breath\\w*|confus\\w*|tired|exhausted|unwell|ill)\\b"), null, listOf("Rest at the same height", "If symptoms get worse", "Get medical help right away if someone high up"))
    )
    private val calmSteps by lazy { (guideById["stay-calm"]?.steps ?: emptyList()).map { LibStep(it.text, stems(it.text)) } }
    private val LEAD_RE = Regex("^(I'm|I am) (so )?sorry|^I hear you|^I'm here", RegexOption.IGNORE_CASE)
    private val NO_ADVICE_RE = Regex("^I (don't|do not) have (any )?checked advice", RegexOption.IGNORE_CASE)

    private fun addRequired(reply: String, msg: String, crisis: Boolean): String {
        var sents = sentList(reply); var changed = false
        if (crisis) {
            val keep = sents.filter { stepMatch(it, calmSteps) == null }
            if (keep.size != sents.size) { sents = keep; changed = true }
        }
        val add = mutableListOf<String>()
        if (!crisis) for (row in reqRows) {
            if (row.id !in guidePool || !row.rx.containsMatchIn(msg) || (row.skip != null && row.skip.containsMatchIn(msg))) continue
            val steps = getSteps(row.id)
            for (pre in row.pre) {
                val st = steps.firstOrNull { it.startsWith(pre) } ?: continue
                if (st !in add && !hasStep(sents.joinToString(" "), st)) add += st
            }
        }
        if (add.isEmpty()) return if (changed) sents.joinToString(" ").trim() else reply
        val rest = sents.filter { !NO_ADVICE_RE.containsMatchIn(it) }
        val lead = rest.takeWhile { LEAD_RE.containsMatchIn(it) }
        return (lead + add.take(3) + rest.drop(lead.size)).joinToString(" ").trim()
    }
'''
kt = sub1(kt, "\n    private fun grounding(ids: List<String>): String", KT_FN + "\n    private fun grounding(ids: List<String>): String", 'kt function')
io.open(KT, 'w', encoding='utf-8', newline='').write(kt)
print('ok: chat-v23.ps1, night/guides-v7.json, ChatEngine.kt, assets/guides.json')
