# v22b: more ways to tell the country (practice set: 911 given in Australia, Ireland, Slovenia, France).
import io, re
p = r'C:\Users\aries\hermes-first-task\ai-experiments\chat-v22.ps1'
s = io.open(p, encoding='ascii').read()
add = {
    'AU': r'|triple (zero|0)|000|servo|tinnie|arvo|bushfire|port macquarie|byron bay|alice springs|uluru|blue mountains|broome|kimberley|nullarbor|stuart highway|great ocean road|grampians|kakadu|fraser island|k''gari|wollongong|geelong|ballarat|bendigo|toowoomba|mackay|rockhampton',
    'NZ': r'|111|tramping|arthur''s pass|arthurs pass|fiordland|milford|tongariro|abel tasman|nelson|coromandel|raglan|hamilton nz|invercargill|west coast nz|kaikoura|mount cook|aoraki|coromandel',
    'GB': r'|999|a&e|snowdon|ben nevis|cairngorms|dartmoor|exmoor|brecon|isle of skye|skye|norfolk|kent|sussex|cumbria|northumberland|motorway services',
    'EU': r'|112|slovenia|bovec|croatia|hungary|romania|bulgaria|slovakia|estonia|latvia|lithuania|luxembourg|iceland|dolomites|chamonix|zermatt|kerry|dingle|connemara|donegal|mayo|killarney|wicklow|limerick|kilkenny|sligo|irish|french|german|spanish|italian|swiss|austrian|dutch|lyon|marseille|nice|bordeaux|florence|venice|milan|naples|seville|valencia|majorca|mallorca|crete|corsica|sardinia|tyrol|bavaria|black forest|provence|normandy|brittany',
}
lines = s.split('\n')
for i, ln in enumerate(lines):
    m = re.match(r"^    (AU|NZ|GB|EU) = '\(\?i\)\\b\((.*)\)\\b'$", ln)
    if m and m.group(1) in add:
        lines[i] = "    %s = '(?i)\\b(%s%s)\\b'" % (m.group(1), m.group(2), add.pop(m.group(1)))
assert not add, add
s = '\n'.join(lines)
io.open(p, 'w', encoding='ascii', newline='').write(s)
print('ok')
