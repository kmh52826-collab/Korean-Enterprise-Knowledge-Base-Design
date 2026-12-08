"""[형식별 처리기] Office(docx/xlsx/pptx/vsdx 계열) · PDF · 그림 · 문서 속 그림 · 메타데이터.
작성자·검토자 같은 숨은 이름, 저장 경로, 외부 링크, 매크로(VBA) 제거와 Excel 숫자 칸·시트 이름·머리글 서식 코드 처리 포함.
"""
import os, re, io, json, zipfile, shutil, sys, html
import engine as E

try:
    import fitz
except Exception:
    fitz = None
try:
    from PIL import Image, ImageDraw
except Exception:
    Image = None


def _blank_like(data):
    try:
        from PIL import Image
        im = Image.open(io.BytesIO(data)); fmt = (im.format or 'PNG').upper(); size = im.size
    except Exception:
        fmt, size = 'JPEG', (1, 1)
    from PIL import Image
    out = io.BytesIO()
    Image.new('RGB', size, (255, 255, 255)).save(out, format='JPEG' if fmt in ('JPEG', 'JPG') else 'PNG')
    return out.getvalue()


def _black_like(data):
    from PIL import Image
    try:
        im = Image.open(io.BytesIO(data)); fmt = (im.format or 'PNG').upper(); size = im.size
    except Exception:
        fmt, size = 'PNG', (300, 100)
    out = io.BytesIO()
    f = 'JPEG' if fmt in ('JPEG', 'JPG') else 'GIF' if fmt == 'GIF' else 'BMP' if fmt == 'BMP' else 'PNG'
    Image.new('RGB', size, (0, 0, 0)).save(out, format=f)
    return out.getvalue()


def _logo_sized_bytes(data):
    try:
        from PIL import Image
        import ocr_mask as OM
        w, h = Image.open(io.BytesIO(data)).size
        return OM._is_logo_sized(w, h)
    except Exception:
        return False


_RASTER_EXT = ('png', 'jpg', 'jpeg', 'bmp', 'gif', 'tif', 'tiff', 'jfif', 'webp')


def is_raster(name, data):
    e = name.lower().rsplit('.', 1)[-1] if '.' in name else ''
    if e in ('emf', 'wmf', 'svg', 'xml', 'rels'):
        return False
    if e in _RASTER_EXT:
        return True
    h = bytes(data[:12]) if data else b''
    return h.startswith(b'\x89PNG') or h.startswith(b'\xff\xd8\xff') or h.startswith(b'GIF8') or h.startswith(b'BM') \
        or h.startswith(b'II*\x00') or h.startswith(b'MM\x00*') or (h.startswith(b'RIFF') and h[8:12] == b'WEBP')


def _render_vector(data):
    try:
        from PIL import Image
        im = Image.open(io.BytesIO(data))
        w0, h0 = im.size
        dpi = 200
        if max(w0, h0) > 0:
            dpi = int(max(96, min(400, 72 * 2400 / max(w0, h0))))
        try:
            im.load(dpi=dpi)
        except TypeError:
            im.load()
        im = im.convert('RGB')
        if max(im.size) > 4000:
            sc = 4000 / max(im.size)
            im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))))
        if max(im.size) >= 1200:
            w_, h_ = im.size
            im = im.resize((max(1, w_ // 2), max(1, h_ // 2)), Image.BOX).resize((w_, h_), Image.LANCZOS)
        out = io.BytesIO()
        im.save(out, format='PNG')
        return out.getvalue()
    except Exception:
        return None


def _force_apply(data, spec, as_png=False):
    from PIL import Image, ImageDraw
    if spec == 'all':
        return _black_like(data)
    try:
        im = Image.open(io.BytesIO(data)); fmt = 'PNG' if as_png else (im.format or 'PNG').upper()
        import ocr_mask as _OM
        im = _OM.to_rgb(im); d = ImageDraw.Draw(im)
        for b in spec:
            d.rectangle([int(v) for v in b], fill=(0, 0, 0))
        out = io.BytesIO()
        im.save(out, format='JPEG' if fmt in ('JPEG', 'JPG') else fmt if fmt in ('PNG', 'GIF', 'BMP') else 'PNG')
        return out.getvalue()
    except Exception:
        return _black_like(data)


_NUMV = re.compile(r'^\s*[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?\s*$')


def _fix_xl_numeric_cells(data):
    s = data.decode('utf-8', 'replace') if isinstance(data, bytes) else data
    if '<c ' not in s:
        return data

    def fix(m):
        attrs, body = m.group(1), m.group(2)
        tm = re.search(r'\st="([^"]*)"', attrs)
        if tm and tm.group(1) not in ('n',):
            return m.group(0)
        vm = re.search(r'<v>([^<]*)</v>', body)
        if not vm or _NUMV.match(html.unescape(vm.group(1))):
            return m.group(0)
        a2 = re.sub(r'\st="n"', '', attrs)
        if '<f' in body:
            return '<c%s t="str">%s</c>' % (a2, body)
        return '<c%s t="inlineStr"><is><t>%s</t></is></c>' % (a2, vm.group(1))
    s2 = re.sub(r'<c(\s[^>]*?)(?<!/)>(.*?)</c>', fix, s, flags=re.S)
    return s2.encode('utf-8') if isinstance(data, bytes) else s2


def _replace_xl_numeric_ids(data, repl_map):
    from decimal import Decimal
    nk = getattr(repl_map, '_xl_numkeys', None)
    if nk is None:
        nk = {k: v for k, v in (repl_map.literals or {}).items() if k and k.isdigit() and len(k) >= 6}
        try:
            repl_map._xl_numkeys = nk
        except Exception:
            pass
    if not nk:
        return data, 0
    s = data.decode('utf-8', 'replace') if isinstance(data, bytes) else data
    cnt = 0

    def fix(m):
        nonlocal cnt
        attrs, body = m.group(1), m.group(2)
        tm = re.search(r'\st="([^"]*)"', attrs)
        if (tm and tm.group(1) != 'n') or '<f' in body:
            return m.group(0)
        vm = re.search(r'<v>([^<]*)</v>', body)
        if not vm:
            return m.group(0)
        v = vm.group(1).strip()
        try:
            fv = float(v)
        except ValueError:
            return m.group(0)
        cands = {v}
        try:
            cands.add(format(Decimal('%.15g' % fv).quantize(Decimal(1)), 'f'))
            if fv == int(fv):
                cands.add('%d' % int(fv))
        except Exception:
            pass
        for c in cands:
            if c in nk:
                cnt += 1
                a2 = re.sub(r'\st="n"', '', attrs)
                return '<c%s t="inlineStr"><is><t>%s</t></is></c>' % (a2, nk[c])
        return m.group(0)
    s2 = re.sub(r'<c(\s[^>]*?)(?<!/)>(.*?)</c>', fix, s, flags=re.S)
    return (s2.encode('utf-8') if isinstance(data, bytes) else s2), cnt


_XL_HF_TAG = re.compile(r'<((?:odd|even|first)(?:Header|Footer))>(.*?)</\1>', re.S)
_XL_HF_CODE = re.compile(r'&(?:"[^"]*"|\d+|K[0-9A-Fa-f]{6}|K\d{2}[+-]\d{3}|[LCRPNDTFAGBIUSXYZHOE&])')


def _replace_xl_headerfooter(data, repl_map):
    s = data.decode('utf-8', 'replace') if isinstance(data, bytes) else data
    if 'Header>' not in s and 'Footer>' not in s:
        return data, 0
    cnt = 0

    def fix(m):
        nonlocal cnt
        raw = html.unescape(m.group(2))
        out, pos = [], 0
        for c in _XL_HF_CODE.finditer(raw):
            seg = raw[pos:c.start()]
            if seg:
                seg2, n = repl_map.apply(seg)
                cnt += n
                out.append(seg2)
            out.append(c.group(0)); pos = c.end()
        seg = raw[pos:]
        if seg:
            seg2, n = repl_map.apply(seg)
            cnt += n
            out.append(seg2)
        new = ''.join(out)
        if new == raw:
            return m.group(0)
        esc = new.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        return '<%s>%s</%s>' % (m.group(1), esc, m.group(1))
    s2 = _XL_HF_TAG.sub(fix, s)
    return (s2.encode('utf-8') if isinstance(data, bytes) else s2), cnt


def _black_png_bytes(w=64, h=64):
    from PIL import Image
    b = io.BytesIO()
    Image.new('RGB', (w, h), (0, 0, 0)).save(b, 'PNG')
    return b.getvalue()


def _empty_cfb():
    import struct
    END, FREE, FATSECT, NOSTREAM = 0xFFFFFFFE, 0xFFFFFFFF, 0xFFFFFFFD, 0xFFFFFFFF
    hdr = bytearray(512)
    hdr[0:8] = bytes.fromhex('D0CF11E0A1B11AE1')
    struct.pack_into('<HHHHH', hdr, 24, 0x003E, 0x0003, 0xFFFE, 9, 6)
    struct.pack_into('<IIIIIIIII', hdr, 40, 0, 1, 1, 0, 0x1000, END, 0, END, 0)
    struct.pack_into('<109I', hdr, 76, *([0] + [FREE] * 108))
    fat = struct.pack('<128I', *([FATSECT, END] + [FREE] * 126))

    def entry(name, typ, color):
        e = bytearray(128)
        if name:
            nb = (name + '\0').encode('utf-16-le'); e[0:len(nb)] = nb
            struct.pack_into('<H', e, 64, len(nb))
        e[66] = typ; e[67] = color
        struct.pack_into('<III', e, 68, NOSTREAM, NOSTREAM, NOSTREAM)
        struct.pack_into('<IQ', e, 116, END if typ == 5 else 0, 0)
        return bytes(e)
    return bytes(hdr) + fat + entry('Root Entry', 5, 1) + entry('', 0, 0) * 3


def _anon_people_part(lname, data, people):
    def alias(nm, pre='사용자'):
        nm = (nm or '').strip()
        if not nm:
            return nm
        if nm not in people:
            people[nm] = '%s%d' % (pre, len(people) + 1)
        return people[nm]

    def attr(s, tag_pat, an, pre='사용자'):
        def f(m):
            el = m.group(0)
            return re.sub(r'(\s%s=")([^"]*)(")' % re.escape(an),
                          lambda a: a.group(1) + _xml_attr_esc(alias(_xml_attr_unesc(a.group(2)), pre)) + a.group(3), el)
        return re.sub(tag_pat, f, s)
    try:
        s = data.decode('utf-8')
    except UnicodeDecodeError:
        return data
    s0 = s
    if re.match(r'xl/comments\d*\.xml$', lname):
        s = re.sub(r'(<author>)(.*?)(</author>)', lambda m: m.group(1) + alias(_xml_attr_unesc(m.group(2)), '작성자') + m.group(3), s, flags=re.S)
    elif lname.startswith('xl/persons/') and lname.endswith('.xml'):
        s = attr(s, r'<person\b[^>]*>', 'displayName', '작성자')
        s = re.sub(r'(<person\b[^>]*\suserId=")[^"]*(")', r'\1\2', s)
        s = re.sub(r'(<person\b[^>]*\sproviderId=")[^"]*(")', r'\1None\2', s)
    elif lname == 'xl/revisions/usernames.xml':
        s = attr(s, r'<userInfo\b[^>]*>', 'name')
    elif lname.startswith('xl/revisions/') and lname.endswith('.xml'):
        s = attr(s, r'<header\b[^>]*>', 'userName')
        s = attr(s, r'<[A-Za-z]+\b[^>]*\sauthor="[^"]*"[^>]*>', 'author', '작성자')
    elif lname == 'xl/workbook.xml':
        s = attr(s, r'<fileSharing\b[^>]*>', 'userName')
        seen = set()

        def cwv(m):
            el = m.group(0)
            mm = re.search(r'\sname="([^"]*)"', el)
            if not mm:
                return el
            nm = _xml_attr_unesc(mm.group(1))
            who, sep, rest = nm.partition(' - ')
            new = alias(who) + sep + rest if sep else alias(nm)
            base, k = new, 2
            while new.lower() in seen:
                new = '%s (%d)' % (base, k); k += 1
            seen.add(new.lower())
            return el[:mm.start(1)] + _xml_attr_esc(new) + el[mm.end(1):]
        s = re.sub(r'<customWorkbookView\b[^>]*>', cwv, s)
    elif lname == 'ppt/commentauthors.xml':
        s = attr(s, r'<p:cmAuthor\b[^>]*>', 'name', '작성자')
        s = re.sub(r'(<p:cmAuthor\b[^>]*\sinitials=")[^"]*(")', r'\1X\2', s)
    elif lname == 'ppt/authors.xml':
        s = attr(s, r'<p188:author\b[^>]*>', 'name', '작성자')
        s = re.sub(r'(<p188:author\b[^>]*\sinitials=")[^"]*(")', r'\1X\2', s)
        s = re.sub(r'(<p188:author\b[^>]*\suserId=")[^"]*(")', r'\1\2', s)
    elif lname == 'word/people.xml':
        s = re.sub(r'(\sw15:author=")[^"]*(")', r'\1작성자\2', s)
        s = re.sub(r'(\sw15:userId=")[^"]*(")', r'\1\2', s)
        n_ = [0]

        def keep_first(m):
            n_[0] += 1
            return m.group(0) if n_[0] == 1 else ''
        s = re.sub(r'<w15:person\b[^>]*/>|<w15:person\b[^>]*>.*?</w15:person>', keep_first, s, flags=re.S)
    return s.encode('utf-8') if s != s0 else data


_PATH_VAL = r'(?:[A-Za-z]:\\|\\\\|file:///)[^"]*'


def _strip_path_meta(lname, data):
    try:
        s = data.decode('utf-8')
    except UnicodeDecodeError:
        return data
    s0 = s
    if lname == 'xl/workbook.xml' and 'absPath' in s:
        s = re.sub(r'<mc:AlternateContent\b[^>]*>(?:(?!</mc:AlternateContent>).)*?<x15ac:absPath\b[^>]*/>(?:(?!</mc:AlternateContent>).)*?</mc:AlternateContent>',
                   '', s, flags=re.S)
        s = re.sub(r'<x15ac:absPath\b[^>]*/>', '', s)
    if 'descr="' in s or 'title="' in s:
        s = re.sub(r'(\s(?:descr|title)=")' + _PATH_VAL + r'(")', r'\1\2', s)
    return s.encode('utf-8') if s != s0 else data


def _xml_attr_unesc(v):
    return v.replace('&quot;', '"').replace('&apos;', "'").replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&')


def _xml_attr_esc(v):
    return v.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;').replace('>', '&gt;')


def _replace_lvltext(data, repl_map):
    s = data.decode('utf-8', 'replace')
    total = 0

    def f(m):
        nonlocal total
        val = E._xunesc(m.group(2), E._UNESC)
        parts = re.split(r'(%[1-9])', val)
        out = []
        for i, p in enumerate(parts):
            if i % 2 == 0 and p:
                p, k = repl_map.apply(p); total += k
            out.append(p)
        if not total:
            return m.group(0)
        return m.group(1) + E._xesc(''.join(out), {'"': '&quot;'}) + m.group(3)
    s2 = re.sub(r'(<w:lvlText\b[^>]*?\sw:val=")([^"]*)(")', f, s)
    return (s2.encode('utf-8'), total) if total else (data, 0)


def process_office(src, dst, repl_map, image_masker=None, force_mask=None):
    force_mask = {k.lower(): v for k, v in (force_mask or {}).items()}
    stats = {'text_repl': 0, 'img_masked': 0, 'props_cleaned': False, 'type': 'office'}
    people_alias = {}
    with zipfile.ZipFile(src, 'r') as zin:
        names = zin.namelist()
        infos = {i.filename: i for i in zin.infolist()}
        hdr_imgs, master_imgs = set(), set()
        for name in names:
            ln = name.lower()
            if ln.endswith('.rels'):
                is_hdr = re.search(r'/(header|footer)\d*\.xml\.rels$', ln) or re.search(r'vmldrawinghf\d*\.vml\.rels$', ln)
                is_mst = re.search(r'/(slidemaster|slidelayout|notesmaster|handoutmaster)\d*\.xml\.rels$', ln)
                if is_hdr or is_mst:
                    for t in re.findall(r'Target="([^"]+)"', zin.read(name).decode('utf-8', errors='replace')):
                        (hdr_imgs if is_hdr else master_imgs).add(t.rsplit('/', 1)[-1].lower())
        vec_new = {}
        for name in names:
            ln = name.lower()
            base = name.rsplit('/', 1)[-1]
            if '/media/' in ln and ln.rsplit('.', 1)[-1] in ('emf', 'wmf'):
                png = _render_vector(zin.read(name)) if image_masker is not None else None
                if base.lower() in hdr_imgs:
                    vec_new[name] = (name[:-len(base)] + base.replace('.', '_') + '.png', _black_like(png), base)
                    stats['hdr_img_black'] = stats.get('hdr_img_black', 0) + 1
                    continue
                if png is None:
                    if base.lower() in force_mask:
                        vec_new[name] = (name[:-len(base)] + base.replace('.', '_') + '.png', _black_like(b''), base)
                        continue
                    stats['vector_img'] = stats.get('vector_img', 0) + 1
                    continue
                stats['vector_checked'] = stats.get('vector_checked', 0) + 1
                if base.lower() in master_imgs and _logo_sized_bytes(png):
                    vec_new[name] = (name[:-len(base)] + base.replace('.', '_') + '.png', _black_like(png), base)
                    continue
                newdata, masked = image_masker(name, png)
                fk = force_mask.get(base.lower()) or force_mask.get(base.replace('.', '_').lower() + '.png')
                if fk:
                    newdata, masked = _force_apply(newdata if masked else png, fk, as_png=True), True
                if masked:
                    vec_new[name] = (name[:-len(base)] + base.replace('.', '_') + '.png', newdata, base)
        vec_tail = [('media/' + b, nn.rsplit('/', 1)[-1]) for (nn, _, b) in vec_new.values()]
        ext_img = {}
        for name in names:
            if name.lower().endswith('.rels'):
                s_ = zin.read(name).decode('utf-8', 'replace')
                for m_ in re.finditer(r'<Relationship\b[^>]*/>', s_):
                    r_ = m_.group(0)
                    if 'TargetMode="External"' in r_ and re.search(r'Type="[^"]*/image"', r_):
                        idm = re.search(r'\bId="([^"]+)"', r_)
                        if idm:
                            ext_img.setdefault(name.lower(), set()).add(idm.group(1))
        vba_parts = {n for n in names if re.search(r'(?i)(?:^|/)vba(?:project(?:signature\w*)?\.bin|data\.xml)$', n)}
        if vba_parts:
            stats['vba_removed'] = len(vba_parts)
        out_buf = io.BytesIO()
        with zipfile.ZipFile(out_buf, 'w', zipfile.ZIP_DEFLATED) as zout:
            for name in names:
                if name in vba_parts:
                    continue
                data = zin.read(name)
                lname = name.lower()
                _u16 = False
                if (lname.endswith('.xml') or lname.endswith('.rels')) and data[:2] in (b'\xff\xfe', b'\xfe\xff'):
                    try:
                        data = data.decode('utf-16').encode('utf-8'); _u16 = True
                    except Exception:
                        _u16 = False
                if vba_parts and (lname.endswith('.rels') or lname == '[content_types].xml'):
                    s_ = data.decode('utf-8', 'replace')
                    s_ = re.sub(r'<(?:Relationship|Override)\b[^>]*(?:vbaProject|vbaData)[^>]*/>', '', s_, flags=re.I)
                    data = s_.encode('utf-8')
                if name in vec_new:
                    nn, nd, _ = vec_new[name]
                    zout.writestr(nn, nd)
                    stats['img_masked'] += 1
                    continue
                if vec_new and lname.endswith('.rels'):
                    s = data.decode('utf-8')
                    for o, nb in vec_tail:
                        s = s.replace(o + '"', 'media/' + nb + '"')
                    data = s.encode('utf-8')
                if vec_new and lname == '[content_types].xml':
                    s = data.decode('utf-8')
                    if not re.search(r'Extension="png"', s, re.I):
                        s = s.replace('</Types>', '<Default Extension="png" ContentType="image/png"/></Types>')
                    data = s.encode('utf-8')
                if lname.endswith('.rels') and ext_img.get(lname):
                    s_ = data.decode('utf-8', 'replace')
                    for rid in ext_img[lname]:
                        s_ = re.sub(r'<Relationship\b[^>]*\bId="%s"[^>]*/>' % re.escape(rid), '', s_)
                    data = s_.encode('utf-8'); stats['ext_image_links'] = stats.get('ext_image_links', 0) + 1
                part_rels = re.sub(r'([^/]+)$', r'_rels/\1.rels', lname)
                if (lname.endswith('.xml') or lname.endswith('.vml')) and b'<v:imagedata' in data and b'o:title="' in data:
                    data = re.sub(rb'(<v:imagedata\b[^>]*?\so:title=")[^"]*(")', rb'\1\2', data)
                if (lname.endswith('.xml') or lname.endswith('.vml')) and (ext_img.get(part_rels) or b'o:href="http' in data):
                    s_ = data.decode('utf-8', 'replace')
                    for rid in ext_img.get(part_rels, ()):
                        s_ = re.sub(r'\s[\w]+:[\w]+="%s"' % re.escape(rid), '', s_)
                    s_ = re.sub(r'\so:href="https?://[^"]*"', '', s_)
                    data = s_.encode('utf-8')
                if lname.endswith('.vml'):
                    data, n = E._replace_generic_xml(data, repl_map)
                    stats['text_repl'] += n
                if lname.endswith('.xml') or lname.endswith('.rels'):
                    if 'word/document.xml' == lname or re.match(r'word/(header|footer)\d*\.xml$', lname) \
                       or lname in ('word/footnotes.xml', 'word/endnotes.xml') \
                       or lname.startswith('word/comments'):
                        data, n1 = E._replace_in_wt_runs(data, repl_map)
                        data, n2 = E._replace_runs_merged(data, repl_map)
                        data, n3 = E._replace_attrs_xml(data, repl_map)
                        stats['text_repl'] += n1 + n2 + n3
                    elif lname == 'docprops/core.xml':
                        data = E._clean_core_xml(data, repl_map)
                        stats['props_cleaned'] = True
                    elif lname == 'docprops/app.xml':
                        data = E._clean_app_xml(data, repl_map)
                        stats['props_cleaned'] = True
                    elif lname.startswith('xl/') or lname.startswith('ppt/') or lname.startswith('word/'):
                        if lname.endswith('.rels'):
                            data, n = E._replace_generic_xml(data, repl_map)
                            stats['text_repl'] += n
                            if b'TargetMode="External"' in data and b'[' in data:
                                def _fix_ext(mm):
                                    r_ = mm.group(0)
                                    if '/hyperlink"' in r_ or 'Target="' not in r_:
                                        return r_
                                    return re.sub(r'Target="[^"]*\[[^"]*"', 'Target="removed_link.xlsx"', r_)
                                data = re.sub(r'<Relationship\b[^>]*TargetMode="External"[^>]*/>', _fix_ext, data.decode('utf-8', 'replace')).encode('utf-8')
                            if b'TargetMode="External"' in data:
                                def _base_ext(mm):
                                    r_ = mm.group(0)
                                    t_ = re.search(r'Target="((?:file:///|[A-Za-z]:\\|\\\\)[^"]*)"', r_)
                                    if not t_:
                                        return r_
                                    from urllib.parse import unquote as _uq
                                    base = re.split(r'[\\/]', _uq(t_.group(1)).rstrip('\\/'))[-1] or 'file'
                                    return r_.replace(t_.group(0), 'Target="%s"' % _xml_attr_esc(base))
                                data = re.sub(r'<Relationship\b[^>]*TargetMode="External"[^>]*/>', _base_ext,
                                              data.decode('utf-8', 'replace')).encode('utf-8')
                        if lname.endswith('.xml'):
                            if b'<a:t' in data:
                                data, n = E._replace_runs_merged_generic(data, repl_map, 'a:p', 'a:t')
                                stats['text_repl'] += n
                            if lname.startswith('xl/') and b'<si' in data:
                                data, n = E._replace_runs_merged_generic(data, repl_map, 'si', 't')
                                stats['text_repl'] += n
                            if lname.startswith('xl/') and b'<is>' in data:
                                data, n = E._replace_runs_merged_generic(data, repl_map, 'is', 't')
                                stats['text_repl'] += n
                            if lname.startswith('xl/') and b'<text>' in data and b'<t' in data:
                                data, n = E._replace_runs_merged_generic(data, repl_map, 'text', 't')
                                stats['text_repl'] += n
                            if lname.startswith('xl/') and b'<r>' in data:
                                data = re.sub(rb'<r>(?:(?!</r>).)*?<t(?:\s[^>]*)?(?:></t>|/>)</r>', b'', data, flags=re.S)
                            if lname.startswith('word/') and b'<w:t' in data:
                                data, n1 = E._replace_in_wt_runs(data, repl_map)
                                stats['text_repl'] += n1
                            data, n = E._replace_generic_xml(data, repl_map)
                            stats['text_repl'] += n
                            if lname.startswith('word/') and b'<w:lvlText' in data:
                                data, n = _replace_lvltext(data, repl_map)
                                stats['text_repl'] += n
                    else:
                        data, n = E._replace_generic_xml(data, repl_map)
                        stats['text_repl'] += n
                    if (lname.startswith('xl/worksheets/') or lname.startswith('xl/chartsheets/')) and lname.endswith('.xml'):
                        data, nh = _replace_xl_headerfooter(data, repl_map)
                        stats['text_repl'] += nh
                    if lname.startswith('xl/worksheets/') and lname.endswith('.xml'):
                        data, nn = _replace_xl_numeric_ids(data, repl_map)
                        stats['text_repl'] += nn
                        data = _fix_xl_numeric_cells(data)
                    if lname.endswith('.xml'):
                        d2 = _anon_people_part(lname, data, people_alias)
                        if d2 is not data:
                            data = d2; stats['people_anon'] = stats.get('people_anon', 0) + 1
                        d3 = _strip_path_meta(lname, data)
                        if d3 is not data:
                            data = d3; stats['path_meta'] = stats.get('path_meta', 0) + 1
                    vk = force_mask.get('vec:' + lname)
                    if vk and lname.endswith('.xml'):
                        import vecmask as _VM
                        x2, nv = _VM.black_vectors(data.decode('utf-8', 'replace'), name, {tuple(t) for t in vk})
                        if nv:
                            data = x2.encode('utf-8'); stats['img_masked'] += nv
                            stats['vector_logo_black'] = stats.get('vector_logo_black', 0) + nv
                    ov = force_mask.get('ovl:' + lname)
                    if ov and lname.endswith('.xml'):
                        import vecmask as _VM
                        x2, nv = _VM.add_overlays(data.decode('utf-8', 'replace'), [tuple(b) for b in ov])
                        if nv:
                            data = x2.encode('utf-8'); stats['img_masked'] += nv
                            stats['overlay_black'] = stats.get('overlay_black', 0) + nv
                elif lname.startswith('docprops/thumbnail'):
                    data = _blank_like(data)
                elif '/embeddings/' in lname and lname.rsplit('.', 1)[-1] in ('docx', 'xlsx', 'pptx', 'docm', 'xlsm', 'pptm', 'vsdx', 'vsdm'):
                    import tempfile
                    td = tempfile.mkdtemp()
                    try:
                        e = '.' + lname.rsplit('.', 1)[-1]
                        a, b = os.path.join(td, 'in' + e), os.path.join(td, 'out' + e)
                        open(a, 'wb').write(data)
                        sub = process_office(a, b, repl_map, image_masker)
                        data = open(b, 'rb').read()
                        stats['text_repl'] += sub.get('text_repl', 0)
                        stats['embedded_done'] = stats.get('embedded_done', 0) + 1
                    finally:
                        shutil.rmtree(td, ignore_errors=True)
                elif '/embeddings/' in lname and lname.rsplit('.', 1)[-1] not in ('png', 'jpg', 'jpeg', 'bmp', 'gif'):
                    stats['embedded_unprocessed'] = stats.get('embedded_unprocessed', 0) + 1
                    stats['embedded_emptied'] = stats.get('embedded_emptied', 0) + 1
                    data = _empty_cfb() if data[:8] == b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1' else b''
                elif '/media/' in lname and lname.rsplit('.', 1)[-1] in ('emf', 'wmf'):
                    pass
                elif '/media/' in lname and lname.rsplit('/', 1)[-1] in hdr_imgs:
                    data = _black_like(data)
                    stats['hdr_img_black'] = stats.get('hdr_img_black', 0) + 1
                elif '/media/' in lname and lname.rsplit('/', 1)[-1] in master_imgs and _logo_sized_bytes(data):
                    data = _black_like(data)
                    stats['img_masked'] += 1
                elif ('/media/' in lname or '/embeddings/' in lname and lname.rsplit('.', 1)[-1] in ('png', 'jpg', 'jpeg', 'bmp', 'gif', 'tif', 'tiff')) and image_masker is not None and \
                     is_raster(lname, data):
                    try:
                        newdata, masked = image_masker(name, data)
                    except Exception as _ex_img:
                        if 'unrecognized' in str(_ex_img) or 'cannot identify' in str(_ex_img) or 'truncated' in str(_ex_img).lower():
                            newdata, masked = _black_png_bytes(), True
                            stats['img_unreadable_black'] = stats.get('img_unreadable_black', 0) + 1
                        else:
                            raise
                    if masked:
                        data = newdata
                        stats['img_masked'] += 1
                    fk = force_mask.get(lname.rsplit('/', 1)[-1])
                    if fk:
                        data = _force_apply(data, fk)
                        stats['img_masked'] += 1
                if _u16:
                    data = data.decode('utf-8', 'replace').encode('utf-16')
                zout.writestr(infos[name], data)
    buf = _fix_xl_sheet_names(out_buf.getvalue(), stats)
    with open(dst, 'wb') as f:
        f.write(buf)
    return stats


def _fix_xl_sheet_names(zbytes, stats=None):
    import io as _io, html as _html
    try:
        zi = zipfile.ZipFile(_io.BytesIO(zbytes))
    except Exception:
        return zbytes
    if 'xl/workbook.xml' not in zi.namelist():
        return zbytes
    wb = zi.read('xl/workbook.xml').decode('utf-8', 'replace')
    names = [_html.unescape(n) for n in re.findall(r'<sheet\b[^>]*?\sname="([^"]*)"', wb)]
    used, ren = set(), {}
    for nm in names:
        new = re.sub(r'[\[\]:*?/\\]', '', nm).strip("'") or 'Sheet'
        if len(new) > 31:
            new = new[:31]
        base, k = new, 1
        while new.lower() in used:
            suf = '~%d' % k
            new = base[:31 - len(suf)] + suf
            k += 1
        used.add(new.lower())
        if new != nm:
            ren[nm] = new
    if not ren:
        return zbytes
    pairs = []
    for old, new in sorted(ren.items(), key=lambda kv: -len(kv[0])):
        for o, n in ((old, new), (_html.escape(old, quote=False), _html.escape(new, quote=False)),
                     (_html.escape(old, quote=True), _html.escape(new, quote=True)),
                     (old.replace("'", "''"), new.replace("'", "''"))):
            if (o, n) not in pairs and o != n:
                pairs.append((o, n))
    out = _io.BytesIO()
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zo:
        for it in zi.infolist():
            data = zi.read(it.filename)
            if it.filename.lower().endswith(('.xml', '.rels', '.vml')):
                s = data.decode('utf-8', 'replace')
                s2 = s
                for o, n in pairs:
                    s2 = s2.replace(o, n)
                if s2 != s:
                    data = s2.encode('utf-8')
            zo.writestr(it, data)
    if stats is not None:
        stats['xl_sheet_renamed'] = len(ren)
    return out.getvalue()


def _rebuild_broken_pdf(src):
    try:
        fitz.TOOLS.mupdf_warnings(reset=True)
        d = fitz.open(src)
        n = d.page_count
        txt = 0
        for i in range(min(n, 5)):
            try:
                txt += len(d[i].get_text().strip())
            except Exception:
                pass
        w = fitz.TOOLS.mupdf_warnings(reset=True) or ''
        if not re.search(r'page tree|not a stream|expected object number', w) or txt > 20:
            d.close(); return None
        import tempfile
        out = fitz.open()
        for i in range(n):
            pg = d[i]
            pm = pg.get_pixmap(dpi=200)
            np_ = out.new_page(width=pg.rect.width, height=pg.rect.height)
            np_.insert_image(np_.rect, pixmap=pm)
        fd, tp = tempfile.mkstemp(suffix='.pdf'); os.close(fd)
        out.save(tp, garbage=4, deflate=True); out.close(); d.close()
        return tp
    except Exception:
        return None


def process_pdf(src, dst, repl_map, scan_only=False):
    stats = {'text_repl': 0, 'type': 'pdf', 'pages': 0}
    if fitz is None:
        shutil.copy2(src, dst)
        stats['error'] = 'no-pymupdf'
        return stats
    rb = _rebuild_broken_pdf(src)
    if rb:
        try:
            st2 = process_pdf(rb, dst, repl_map, scan_only=scan_only)
            st2['rebuilt_from_render'] = True
            return st2
        finally:
            try:
                os.remove(rb)
            except OSError:
                pass
    try:
        doc = fitz.open(src)
    except Exception as e:
        raise RuntimeError('pdf open-fail: %s' % e)
    if doc.needs_pass:
        raise RuntimeError('pdf encrypted')
    stats['pages'] = doc.page_count
    literals = [o for o in repl_map.literals.keys() if o and len(o) >= 2]
    from engine import _short_ascii_pat
    img_cache = {}
    stats.setdefault('img_masked', 0); stats.setdefault('scan_pages', 0)
    odoc = fitz.open(src)
    for page in doc:
        words = None
        try:
            for w in list(page.widgets() or []):
                if w.field_type == getattr(fitz, 'PDF_WIDGET_TYPE_SIGNATURE', 7):
                    r_ = fitz.Rect(w.rect)
                    page.delete_widget(w)
                    page.add_redact_annot(r_, fill=(0, 0, 0))
                    stats['sig_widgets'] = stats.get('sig_widgets', 0) + 1
                else:
                    fv = w.field_value
                    if isinstance(fv, str) and fv:
                        nv, n_ = repl_map.apply(fv)
                        if n_:
                            w.field_value = nv; w.update(); stats['text_repl'] += n_
            for a in list(page.annots() or []):
                info = a.info or {}
                c = info.get('content') or ''
                nv, n_ = repl_map.apply(c) if c else (c, 0)
                if n_:
                    info['content'] = nv; a.set_info(info); a.update(); stats['text_repl'] += n_
        except Exception as ex:
            stats['widget_error'] = str(ex)[:80]
        found_keys = set()
        try:
            spans = _pdf_char_spans(page, repl_map)
        except Exception as ex:
            spans = []; stats['char_span_error'] = str(ex)[:80]
        if any(r.width < 1.0 and len(key.strip()) > 1 for rects, _, key in spans for r in rects[:1]):
            _pdf_page_to_masked_image(page, repl_map, render_from=odoc[page.number])
            stats['raster_pages'] = stats.get('raster_pages', 0) + 1
            continue
        for rects, label, key in spans:
            for k, r in enumerate(rects):
                _redact_text(page, r, label if k == 0 else '')
            stats['text_repl'] += 1
            found_keys.add(key)
        for orig in literals:
            if orig in found_keys:
                continue
            bp = _short_ascii_pat(orig)
            if bp is not None:
                if words is None:
                    try:
                        words = page.get_text('words')
                    except Exception:
                        words = []
                for w in words:
                    if bp.search(w[4]):
                        _redact_text(page, fitz.Rect(w[:4]), bp.sub(repl_map.literals[orig].replace('\\', r'\\'), w[4]))
                        stats['text_repl'] += 1
                continue
            try:
                rects = page.search_for(orig)
            except Exception:
                rects = []
            for r in rects:
                _redact_text(page, r, repl_map.literals[orig])
                stats['text_repl'] += 1
        try:
            _pdf_mask_images(page, repl_map, stats, img_cache)
        except Exception as ex:
            stats['img_error'] = str(ex)[:120]
            raise
        try:
            nvec = len(page.get_drawings())
        except Exception:
            nvec = 0
        if nvec > 50:
            for b in _pdf_ocr_id_boxes(odoc[page.number], repl_map, dpi=150):
                f = 72.0 / 150
                page.add_redact_annot(fitz.Rect(b[0] * f, b[1] * f, b[2] * f, b[3] * f) * page.derotation_matrix, fill=(0, 0, 0))
            stats['vector_ocr_pages'] = stats.get('vector_ocr_pages', 0) + 1
        try:
            page.apply_redactions(images=getattr(fitz, 'PDF_REDACT_IMAGE_PIXELS', 2))
        except TypeError:
            page.apply_redactions()
        try:
            left = repl_map.find_spans(page.get_text())
        except Exception:
            left = []
        if left:
            _pdf_page_to_masked_image(page, repl_map, render_from=odoc[page.number])
            stats['raster_pages'] = stats.get('raster_pages', 0) + 1
    try:
        doc.set_metadata({'author': '', 'title': doc.metadata.get('title', '') if doc.metadata else ''})
    except Exception:
        pass
    try:
        doc.save(dst, garbage=3, deflate=True)
    except Exception:
        doc.save(dst)
    doc.close()
    return stats


def _pdf_word_rects(page, repl_map):
    words = page.get_text('words')
    lines = {}
    for w in words:
        lines.setdefault((w[5], w[6]), []).append(w)
    out = []
    for key, ws in lines.items():
        ws.sort(key=lambda w: w[0])
        text, spans = '', []
        for w in ws:
            if text:
                text += ' '
            spans.append((len(text), len(text) + len(w[4]), w)); text += w[4]
        for s, e, _ in repl_map.find_spans(text):
            r = None
            for a, b, w in spans:
                if b > s and a < e:
                    rr = fitz.Rect(w[:4])
                    if rr.width < 1.0:
                        continue
                    r = rr if r is None else (r | rr)
            if r is not None:
                out.append(r)
    return out


def _pdf_ocr_id_boxes(src_page, repl_map, dpi=200, im=None):
    import ocr_mask as OM
    from PIL import Image
    surfaces = OM.img_surfaces(repl_map.literals)
    if im is None:
        im = Image.open(io.BytesIO(src_page.get_pixmap(dpi=dpi).tobytes('png'))).convert('RGB')
    boxes, _ = OM._detect_boxes(im, surfaces, maxside=3200)
    boxes += OM.scan_extra_boxes(im)
    raw = OM._LAST_RAW
    if raw is not None:
        res, res_inv, sc, _, _ = raw
        ns_lab = {re.sub(r'\s+', '', k): v for k, v in repl_map.literals.items() if len(re.sub(r'\s+', '', k)) >= 4}
        ns = set(ns_lab)
        for rr in (res, res_inv):
            for box, txt, score in (rr or []):
                tn = re.sub(r'\s+', '', txt)
                hit = [k for k in ns if k in tn]
                rx = re.search(r'(?<!\d)\d{3}-\d{2}-\d{5}(?!\d)|(?<![A-Za-z0-9._%+\-])[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}', tn)
                fs = repl_map.find_spans(txt)
                if not (hit or rx or fs):
                    continue
                xs = [p[0] for p in box]; ys = [p[1] for p in box]
                x1, y1, x2, y2 = min(xs) / sc, min(ys) / sc, max(xs) / sc, max(ys) / sc
                rng = []
                for k in hit:
                    i = tn.find(k); rng.append((i, len(tn) if ns_lab.get(k) == '[주소삭제]' else i + len(k)))
                if rx:
                    rng.append(rx.span())
                r_ = len(tn) / max(1, len(txt))
                rng += [(int(s * r_), int(e * r_ + 0.999)) for s, e, _ in fs]
                s0, e0 = min(r[0] for r in rng), max(r[1] for r in rng)
                one_line = (y2 - y1) > 0 and (x2 - x1) / (y2 - y1) >= 0.35 * len(tn)
                if len(tn) > 0 and one_line and e0 - s0 <= len(tn) - 2:
                    cw = (x2 - x1) / len(tn)
                    x1, x2 = x1 + max(0, s0 - 1) * cw, x1 + min(len(tn), e0 + 1) * cw
                boxes.append((x1 - 3, y1 - 3, x2 + 3, y2 + 3))
    return boxes


def _pdf_page_to_masked_image(page, repl_map, dpi=200, render_from=None):
    from PIL import Image, ImageDraw
    src_page = render_from or page
    im = Image.open(io.BytesIO(src_page.get_pixmap(dpi=dpi).tobytes('png'))).convert('RGB')
    boxes = _pdf_ocr_id_boxes(src_page, repl_map, dpi=dpi, im=im)
    d = ImageDraw.Draw(im)
    for b in boxes:
        d.rectangle([int(v) for v in b], fill=(0, 0, 0))
    buf = io.BytesIO(); im.save(buf, format='PNG')
    unrot = page.rect * page.derotation_matrix
    page.add_redact_annot(unrot)
    try:
        page.apply_redactions(images=getattr(fitz, 'PDF_REDACT_IMAGE_REMOVE', 1), graphics=getattr(fitz, 'PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED', 2))
    except TypeError:
        page.apply_redactions()
    page.insert_image(unrot, stream=buf.getvalue(), rotate=page.rotation)


def _pdf_char_spans(page, repl_map):
    raw = page.get_text('rawdict')
    chars, boxes = [], []
    for b in raw.get('blocks', []):
        if b.get('type') != 0:
            continue
        for ln in b.get('lines', []):
            for sp in ln.get('spans', []):
                for c in sp.get('chars', []):
                    chars.append(c.get('c', '')); boxes.append(c.get('bbox'))
            chars.append('\n'); boxes.append(None)
    text = ''.join(chars)
    out = []
    found = [(s, e, lab, list(range(s, e))) for s, e, lab in repl_map.find_spans(text)]
    n = len(chars)

    def _single(j):
        return 0 <= j < n and chars[j] not in (' ', '\n') and (j == 0 or chars[j - 1] in (' ', '\n')) and (j == n - 1 or chars[j + 1] in (' ', '\n'))
    keep = [i for i, c in enumerate(chars) if not (c == ' ' and _single(i - 1) and _single(i + 1))]
    if len(keep) < n:
        ctext = ''.join(chars[i] for i in keep)
        covered = set(i for _, _, _, idx in found for i in idx)
        for s, e, lab in repl_map.find_spans(ctext):
            idx = keep[s:e]
            if idx and not covered.intersection(idx):
                found.append((idx[0], idx[-1] + 1, lab, idx))
    for s, e, lab, idx in found:
        rects = []
        cur = None
        for i in idx:
            bb = boxes[i]
            if bb is None:
                if cur is not None:
                    rects.append(cur); cur = None
                continue
            r = fitz.Rect(bb)
            if cur is not None and abs(r.y0 - cur.y0) < 0.6 * max(1, cur.height):
                cur |= r
            else:
                if cur is not None:
                    rects.append(cur)
                cur = r
        if cur is not None:
            rects.append(cur)
        if rects:
            out.append((rects, lab, text[s:e]))
    return out


def _redact_text(page, r, repl):
    r = fitz.Rect(r).normalize()
    if r.is_infinite or r.width < 0.5 or r.height < 0.5:
        r = fitz.Rect(r.x0 - 0.5, r.y0 - 0.5, max(r.x1, r.x0 + 1) + 0.5, max(r.y1, r.y0 + 1) + 0.5)
    try:
        page.add_redact_annot(r, text=repl, fontname='korea', fill=(1, 1, 1), text_color=(0, 0, 0), fontsize=7)
    except Exception:
        page.add_redact_annot(r, fill=(0, 0, 0))


def _pdf_mask_images(page, repl_map, stats, cache):
    import ocr_mask as OM
    from PIL import Image
    surfaces = OM.img_surfaces(repl_map.literals)
    pr = page.rect
    infos = page.get_image_info(xrefs=True)
    txtlen = len(page.get_text('text').strip())
    big = [i for i in infos if fitz.Rect(i['bbox']).get_area() >= 0.5 * pr.get_area()]
    if txtlen < 30 and big:
        pix = page.get_pixmap(dpi=150)
        im = Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')
        boxes, _ = OM._detect_boxes(im, surfaces, maxside=2400)
        boxes += OM.scan_extra_boxes(im)
        sx, sy = pr.width / im.width, pr.height / im.height
        for (x1, y1, x2, y2) in boxes:
            page.add_redact_annot(fitz.Rect(pr.x0 + x1 * sx, pr.y0 + y1 * sy, pr.x0 + x2 * sx, pr.y0 + y2 * sy) * page.derotation_matrix,
                                  fill=(0, 0, 0))
        stats['scan_pages'] += 1
        stats['img_masked'] += len(boxes)
        return
    for info in infos:
        bb = (fitz.Rect(info['bbox']) * page.rotation_matrix) & pr
        if bb.is_empty or bb.width < 6 or bb.height < 6:
            continue
        xref = info.get('xref', 0)
        if (info.get('width') or 0) * (info.get('height') or 0) < 64:
            continue
        key = ('clip', page.number, tuple(round(v) for v in bb))
        if key in cache:
            boxes, (iw, ih) = cache[key]
        else:
            dpi = int(max(150, min(400, 72.0 * 700 / max(1.0, bb.width, bb.height))))
            pix = page.get_pixmap(clip=bb, dpi=dpi)
            im = Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')
            boxes, _ = OM._detect_boxes(im, surfaces)
            iw, ih = im.size
            cache[key] = (boxes, (iw, ih))
        sx, sy = bb.width / iw, bb.height / ih
        for (x1, y1, x2, y2) in boxes:
            page.add_redact_annot(fitz.Rect(bb.x0 + x1 * sx, bb.y0 + y1 * sy, bb.x0 + x2 * sx, bb.y0 + y2 * sy) * page.derotation_matrix,
                                  fill=(0, 0, 0))
        stats['img_masked'] += 1 if boxes else 0


def process_image(src, dst, boxes, fill=(0, 0, 0)):
    stats = {'type': 'image', 'img_masked': 0}
    with open(src, 'rb') as f:
        data = f.read()
    if boxes:
        newdata, n = E.mask_image_bytes(data, boxes, fill=fill)
        data = newdata
        stats['img_masked'] = n
    with open(dst, 'wb') as f:
        f.write(data)
    return stats


def copy_through(src, dst):
    shutil.copy2(src, dst)
    return {'type': 'copy'}


def extract_office_text(src):
    chunks = []
    try:
        with zipfile.ZipFile(src, 'r') as z:
            for name in z.namelist():
                l = name.lower()
                if l.endswith('.xml') and ('document.xml' in l or 'sharedstrings' in l
                        or '/slides/' in l or l.endswith('app.xml') or l.endswith('core.xml')
                        or '/notesslide' in l or 'header' in l or 'footer' in l
                        or '/slidemasters/' in l or '/slidelayouts/' in l or '/drawings/' in l
                        or '/charts/' in l or 'footnotes' in l or 'endnotes' in l or 'comments' in l
                        or l.startswith('visio/')):
                    try:
                        t = z.read(name).decode('utf-8', errors='replace')
                        if l.endswith('app.xml') or l.endswith('core.xml'):
                            t = re.sub(r'<[^>]+>', ' ', t)
                        else:
                            t = re.sub(r'<(wp:posOffset|wp:align|wp14:pctWidth|wp14:pctHeight|wp14:pctPosHOffset|wp14:pctPosVOffset)>[^<]*</\1>', '', t)
                            t = re.sub(r'</(?:w:p|a:p|si|w:tc|a:tc|c|row|w:tr|a:tr|Text|Shape)>', '\n', t)
                            t = re.sub(r'<(?:w:tab|w:br|a:br|w:cr)\b[^>]*/>', ' ', t)
                            t = re.sub(r'<[^>]+>', '', t)
                        import html as _html
                        chunks.append(_html.unescape(t))
                    except Exception:
                        pass
                elif l.endswith('.rels'):
                    try:
                        chunks += re.findall(r'Target="([^"]+)"\s+TargetMode="External"', z.read(name).decode('utf-8', errors='replace'))
                    except Exception:
                        pass
                elif '/embeddings/' in l and l.rsplit('.', 1)[-1] in ('docx', 'xlsx', 'pptx', 'docm', 'xlsm', 'pptm', 'vsdx', 'vsdm'):
                    import tempfile
                    td = tempfile.mkdtemp()
                    try:
                        a = os.path.join(td, 'e.' + l.rsplit('.', 1)[-1])
                        open(a, 'wb').write(z.read(name))
                        chunks.append(extract_office_text(a))
                    except Exception:
                        pass
                    finally:
                        shutil.rmtree(td, ignore_errors=True)
    except Exception:
        pass
    return '\n'.join(chunks)


def extract_pdf_text(src, max_pages=50):
    if fitz is None:
        return ''
    try:
        doc = fitz.open(src)
    except Exception:
        return ''
    out = []
    for i, page in enumerate(doc):
        if i >= max_pages:
            break
        try:
            out.append(page.get_text())
        except Exception:
            pass
    doc.close()
    return '\n'.join(out)
