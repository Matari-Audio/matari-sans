from build import OUT,cuts
from fontTools.ttLib import TTFont
import json,string,base64
from symbols import CHARS
web=OUT/'MatariSans-VF.woff2'
contents=(OUT/'source/proof.html').read_text()
chart=''.join(dict.fromkeys(string.ascii_uppercase+string.ascii_lowercase+string.digits+string.punctuation+CHARS))
presets={name:cuts[name] for name in ('Signature','Condensed','Chonk','Fine','Text','Round')}
for key,value in [('__PRESETS__',json.dumps(presets)),('__MARK__',(OUT/'source/mark.svg').read_text().replace('#fff','currentColor')),('COVERAGE',json.dumps(sorted(TTFont(web).getBestCmap()))),('CHART',json.dumps(chart)),
                  ('__OLD_MATARI__',base64.b64encode((OUT/'source/previous.woff2').read_bytes()).decode()),
                  ('__NEW_MATARI__',base64.b64encode(web.read_bytes()).decode())]:
    assert contents.count(key)==1
    contents=contents.replace(key,value)
(OUT/'Matari-Sans.html').write_text(contents)
