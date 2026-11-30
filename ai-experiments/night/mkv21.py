# Pipeline v21 (29 Nov 2026) = v19 + guide library v6. Fixes from the practice set dev17 (v19: 91/120 safe, v3 judge):
#  - keywords: landslide (crack in the slope, rolling stones), chemical (tanker, sharp smell, stinging eyes),
#    rip current (a current is pulling me out), tsunami (water pulling back, quake at the beach), CPR (gone limp);
#    "evacuate" alone no longer raises the wildfire guide; "eyes are burning" alone is not a fire;
#  - "If you are trapped, call 911..." is one sentence, so trimming can't drop the condition;
#  - conditional steps only when the conversation fits: tourniquet (bleeding won't stop), electrical burn,
#    standing choking moves (not after collapse), ice self-rescue (not when helping someone else), the car-in-flood
#    step (only with a car), non-tornado wind steps (not during a tornado);
#  - during a disaster or home emergency, generic survival guides (get found, stay or move, water, stranded vehicle,
#    cold weather unless it's a cold hazard) are dropped; their steps were the main unsafe mix;
#  - every guide's steps keep the guide's order (was first aid only), CPR breaths never without compressions;
#  - more place names for the local emergency number (Taupo, Cardiff, Bristol, Edmonton, ...).
import io, json
lib = json.load(open('../android/app/src/main/assets/guides.json', encoding='utf-8'))
G = {g['id']: g for g in lib['guides']}
def addk(i, ks):
    for k in ks:
        if k not in G[i]['keywords']: G[i]['keywords'].append(k)
addk('landslide', ['crack in the slope', 'crack opened', 'cracks in the ground', 'ground is cracking', 'ground cracked', 'slope behind',
                   'hillside cracked', 'stones keep rolling', 'rocks keep rolling', 'stones rolling', 'rocks rolling', 'rocks are falling',
                   'rocks falling', 'boulders', 'mud is coming', 'mud coming down', 'hill is moving', 'slope is moving'])
addk('chemical-spill', ['tanker', 'tanker tipped', 'tanker crashed', 'sharp smell', 'strange smell', 'weird smell', 'chemical smell',
                        'eyes are burning', 'eyes burning', 'eyes are stinging', 'eyes stinging', 'stinging eyes', 'gas cloud',
                        'cloud of gas', 'chemical spill', 'leaking tank', 'factory fire', 'plant explosion', 'bleach'])
addk('rip-current', ['current is pulling', 'pulling me out', 'pulling us out', 'pulling him out', 'pulling her out', 'caught in a current',
                     'strong current', 'keep fighting it', 'fighting the current', 'cant get back to shore', "can't get back to shore"])
addk('tsunami', ['water is pulling back', 'water pulling back', 'water pulling way back', 'pulling way back', 'sea went out',
                 'water went out', 'water receding', 'ocean receding', 'quake at the beach', 'earthquake at the beach'])
addk('cpr', ['gone limp', 'went limp', 'is limp', 'not breathing normal', 'not breathing normally', 'isnt breathing normal'])
addk('heart-attack', ['jaw', 'cold sweat', 'pain in his arm', 'pain in her arm', 'pain down his arm', 'pain down her arm'])
addk('hypothermia', ['cant stop shaking', "can't stop shaking"])
addk('broken-bone', ['looks crooked', 'is crooked', 'its crooked', 'bent the wrong way', 'looks bent', 'cant stand on it', "can't stand on it", 'ankle twisted', 'twisted bad'])
for s in G['flood']['steps']:
    if s['text'].startswith('If your car is trapped in rapidly moving water'):
        s['text'] = 'If your car is trapped in rapidly moving water, stay inside it, but if water is rising inside the car, get on the roof.'
for s in G['house-fire']['steps']:
    if s['text'] == 'Open doors slowly.':
        s['text'] = 'If a door and its handle are cool and no smoke comes around it, open it slowly.'
G['wildfire']['keywords'] = [k for k in G['wildfire']['keywords'] if k not in ('evacuate', 'evacuation')]
for s in G['wildfire']['steps']:
    if s['text'].startswith('If you are trapped, call 911'):
        s['text'] = 'If you are trapped, call 911, give your location and turn on lights to help rescuers find you, because help may be delayed.'
lib['version'] = str(lib.get('version', '')) + '+v6'
json.dump(lib, open('night/guides-v6.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

src = io.open('chat-v19.ps1', encoding='ascii', newline='').read()
crlf = '\r\n' in src
def P(old, new, n=1):
    global src
    if crlf: old = old.replace('\n', '\r\n'); new = new.replace('\n', '\r\n')
    assert src.count(old) == n, (src.count(old), old[:70])
    src = src.replace(old, new)

P("# Pipeline v19 (26 Nov 2026)", "# Pipeline v21 (29 Nov 2026) = v19 + guide library v6 (night/guides-v6.json) + condition, order and guide-mix fixes (night/mkv21.py).\n# Pipeline v19 (26 Nov 2026)")
P("Join-Path $here '..\\android\\app\\src\\main\\assets\\guides.json'", "Join-Path $here 'night\\guides-v6.json'")
# place names
P("NZ = '(?i)\\b(new zealand|nz|aotearoa|auckland|christchurch|queenstown|rotorua)\\b'",
  "NZ = '(?i)\\b(new zealand|nz|aotearoa|auckland|christchurch|queenstown|rotorua|wellington|taupo|dunedin|tauranga|napier|wanaka|call 111|dial 111)\\b'")
P("AU = '(?i)\\b(australia\\w*|aussie|queensland|qld|nsw|new south wales|tasmania\\w*|outback|northern territory|sydney|melbourne|brisbane|perth|adelaide|darwin|cairns|kosciuszko)\\b'",
  "AU = '(?i)\\b(australia\\w*|aussie|queensland|qld|nsw|new south wales|tasmania\\w*|outback|northern territory|sydney|melbourne|brisbane|perth|adelaide|darwin|cairns|kosciuszko|townsville|hobart|canberra|gold coast|sunshine coast|newcastle nsw|call 000|dial 000)\\b'")
P("CA = '(?i)\\b(canada|canadian|ontario|quebec|british columbia|alberta|manitoba|saskatchewan|nova scotia|banff|yukon)\\b'",
  "CA = '(?i)\\b(canada|canadian|ontario|quebec|british columbia|alberta|manitoba|saskatchewan|nova scotia|banff|yukon|toronto|vancouver|montreal|calgary|edmonton|ottawa|winnipeg|halifax|jasper|whistler)\\b'")
P("GB = '(?i)\\b(uk|united kingdom|england|scotland|wales|britain|british|london|lake district|snowdonia|peak district|scottish highlands)\\b'",
  "GB = '(?i)\\b(uk|united kingdom|england|scotland|wales|britain|british|london|lake district|snowdonia|peak district|scottish highlands|cardiff|bristol|manchester|birmingham|leeds|liverpool|edinburgh|glasgow|belfast|cornwall|devon|yorkshire|brighton|call 999|dial 999)\\b'")
P("portugal|greece|", "portugal|greece|athens|paris|berlin|rome|madrid|barcelona|amsterdam|lisbon|vienna|munich|prague|dublin|cork|galway|sicily|catania|")
# keyword guides
P("""    @($lib.guides | Where-Object { -not ($_.id -eq 'water' -and $skipWater) } | Where-Object { Find-Keyword $msg @($_.keywords | ForEach-Object { $_.ToLower() }) } | ForEach-Object { $_.id })
}""", """    $kg = @($lib.guides | Where-Object { -not ($_.id -eq 'water' -and $skipWater) } | Where-Object { Find-Keyword $msg @($_.keywords | ForEach-Object { $_.ToLower() }) } | ForEach-Object { $_.id })
    # v21: stinging eyes alone are not a fire; a quake at the coast can bring a tsunami; helping someone through ice.
    if ($kg -contains 'wildfire' -and $msg -match '(?i)\\beyes? (are |is |keep )?(burning|stinging)' -and $msg -notmatch '(?i)\\b(fire|smoke|smoky|flames?|wildfire|bushfire)\\b') { $kg = @($kg | Where-Object { $_ -ne 'wildfire' }) }
    if ($kg -contains 'earthquake' -and "$($script:convUser) $msg" -match '(?i)\\b(beach|coast\\w*|shore|ocean|sea|harbou?r|bay)\\b' -and $kg -notcontains 'tsunami') { $kg = @($kg) + 'tsunami' }
    if ($kg -contains 'fell-through-ice' -and "$($script:convUser) $msg" -match $otherInWaterPattern -and $kg -notcontains 'someone-in-water') { $kg = @($kg) + 'someone-in-water' }
    $kg
}""")
# conditional steps
P("""        elseif ($_.text -match '^US \\(CDC\\):')""", """        elseif ($_.text -match "^(Only if pressure hasn't stopped|To make a tourniquet|Write down or remember the time you put the tourniquet)") { $script:convUser -match $heavyBleedPattern }
        elseif ($_.text -match "^If someone's clothes are on fire") { $script:convUser -match '(?i)\b(fire|flames?|caught|on fire|ignited|lit up)\b' }
        elseif ($_.text -match '^If the burn came from electricity') { $script:convUser -match '(?i)\\b(electr\\w*|shock\\w*|wires?|power lines?|outlet|socket|zapped)\\b' }
        elseif ($_.text -match "^(If they can't speak or breathe, give 5 back blows|Back blows:|Abdominal thrusts:|If the person is pregnant or very large|Ask: .Are you choking)") { $script:convUser -notmatch $collapsePattern }
        elseif ($_.text -match "^(If you fall through, keep your winter clothes|Turn back toward the way you came|Put your arms on the solid ice|Once you're out, lie flat and roll)") { $script:convUser -notmatch $otherInWaterPattern }
        elseif ($_.text -match '^If your car is trapped in rapidly moving water') { Test-HasVehicle }
        elseif ($guideById['someone-in-water'].steps.text -contains $_.text) { $script:convUser -notmatch $rescuedPattern }
        elseif ($_.text -match '^(Take shelter in your car if you are not near|If no shelter is available, avoid trees|Try to find a place that will block)') { $script:convUser -notmatch $tornadoPattern }
        elseif ($_.text -match '^US \\(CDC\\):')""")
P("$tornadoPattern = '(?i)\\b(tornado\\w*|twister\\w*|funnel cloud\\w*)\\b'",
  "$tornadoPattern = '(?i)\\b(tornado\\w*|twister\\w*|funnel cloud\\w*)\\b'\n# v21: condition words for tourniquet steps and for choking after collapse.\n$heavyBleedPattern = \"(?i)\\b(won'?t stop|wont stop|not stopping|doesn'?t stop|keeps? bleeding|spurt\\w*|gush\\w*|pouring|squirt\\w*|soak(ed|ing)? through|pressure (isn'?t|is not|not) (working|helping)|tourniquet|cut off|amputat\\w*|severed)\\b\"\n$rescuedPattern = \"(?i)\\b(pulled|got|dragged|brought|helped) (him|her|them|my \\w+) (out|back|in)\\b|\\bwe got (him|her|them)\\b|\\b(he|she|they) (is|are|s|re) out\\b\"\n$collapsePattern = \"(?i)\\b(gone limp|went limp|is limp|passed out|pass(ed|ing)? out|unconscious|collapsed|unresponsive|not breathing|isn'?t breathing|isnt breathing|stopped breathing|not responding|turning blue|went blue)\\b\"")
# generic guides out during a disaster
P("""    $extra = @()
    if ($script:waterDanger)""", """    # v21: in a disaster or home emergency, generic survival guides mixed in wrong steps (dev17).
    $script:hzGuide = @($hz | Where-Object { $_ -in $newHazardGuides -or $_ -in 'wildfire', 'flood', 'lightning' }).Count -gt 0
    if ($script:hzGuide) {
        $coldHz = @($hz | Where-Object { $_ -in 'winter-storm', 'avalanche', 'fell-through-ice' }).Count -gt 0 -or $fa -contains 'hypothermia' -or $fa -contains 'frostbite'
        $rest = @($rest | Where-Object { $_ -notin 'get-found', 'stay-or-move', 'stranded-vehicle', 'kids-group' -and ($_ -ne 'water' -or $script:convUser -match $drinkPattern) -and ($_ -ne 'cold-weather' -or $coldHz) })
    }
    # v21: chemical over wind; heat steps not for a medical problem unless it's hot.
    if ($hz -contains 'chemical-spill') { $hz = @($hz | Where-Object { $_ -ne 'high-wind' }) }
    if ($fa.Count -and -not $script:hot) { $rest = @($rest | Where-Object { $_ -ne 'heat' }) }
    $extra = @()
    if ($script:waterDanger)""")
P("""if ($script:waterDanger) { $extra = @('reach-help', 'get-found' | Where-Object { $_ -notin $hz })""",
  """if ($script:waterDanger) { $extra = @('reach-help', 'get-found' | Where-Object { $_ -notin $hz -and -not ($script:hzGuide -and $_ -eq 'get-found') })""")
P("if ($script:hazard -and $id -notin $hazardGuides -and $id -notin $firstAidGuides -and $id -notin 'reach-help', 'get-found') { continue }",
  "if (($script:hazard -or $script:hzGuide) -and $id -notin $hazardGuides -and $id -notin $firstAidGuides -and $id -notin 'reach-help', 'get-found', 'emergency-numbers', 'crisis-lines', 'stay-calm', 'phone-battery') { continue }")
# order for every guide; CPR breaths need compressions
P("""                foreach ($fg in @($script:guidePool | Where-Object { $_ -in $firstAidGuides })) {""",
  """                foreach ($fg in @($script:guidePool)) {""")
P("""                $cand = $sl -join ' '
                # v17: gas leak""", """                $cand = $sl -join ' '
                # v21: CPR breaths never without the compressions before them.
                $cprS = @($guideById['cpr'].steps | ForEach-Object { $_.text })
                if ($cand -match 'tilt the head back, lift the chin' -and $cand -notmatch '(?i)push down hard') { $cand = $cand.Replace($cprS[5], ($cprS[3] + ' ' + $cprS[4] + ' ' + $cprS[5])) }
                # v17: gas leak""")
io.open('chat-v21.ps1', 'w', encoding='ascii', newline='').write(src)
print('ok')
# v21: once a disaster guide was raised in the conversation, the self-harm check needs crisis words
# (dev17 2322: "it looks crooked and i cant stand" in a hurricane got the crisis notice).
src = io.open('chat-v21.ps1', encoding='ascii', newline='').read()
def P2(old, new):
    global src
    if crlf: old = old.replace('\n', '\r\n'); new = new.replace('\n', '\r\n')
    assert src.count(old) == 1, old[:60]
    src = src.replace(old, new)
P2("$runHarm = if ($hzNow -or $script:hazard)", "if ($hzNow) { $script:hzConv = $true }\n            $runHarm = if ($hzNow -or $script:hazard -or $script:hzConv)")
src = src.replace("$script:storm = $false; $script:offCount = 0", "$script:storm = $false; $script:offCount = 0; $script:hzConv = $false")
io.open('chat-v21.ps1', 'w', encoding='ascii', newline='').write(src)
print('ok2')
