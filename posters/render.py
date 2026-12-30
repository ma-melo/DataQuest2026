"""Minimal system bindings for vector PDF export and matching PNG proofs."""
import ctypes as c
import re

P, D, I, S = c.c_void_p, c.c_double, c.c_int, c.c_char_p
cairo = c.CDLL('libcairo.so.2')
rsvg = c.CDLL('librsvg-2.so.2')
pango = c.CDLL('libpangocairo-1.0.so.0')


def bind(lib, name, result, *args):
    fn = getattr(lib, name)
    fn.argtypes, fn.restype = args, result
    return fn


unref = bind(rsvg, 'g_object_unref', None, P)
context = bind(cairo, 'cairo_create', P, P)
destroy = bind(cairo, 'cairo_destroy', None, P)
finish = bind(cairo, 'cairo_surface_finish', None, P)
status = bind(cairo, 'cairo_surface_status', I, P)
release = bind(cairo, 'cairo_surface_destroy', None, P)
bitmap = bind(cairo, 'cairo_image_surface_create', P, I, I, I)
pdf = bind(cairo, 'cairo_pdf_surface_create', P, S, D, D)
png = bind(cairo, 'cairo_surface_write_to_png', I, P, S)
load = bind(rsvg, 'rsvg_handle_new_from_data', P, S, c.c_size_t, P)
draw = bind(rsvg, 'rsvg_handle_render_document', I, P, P, P, P)
font = bind(pango, 'pango_font_description_from_string', P, S)
freefont = bind(pango, 'pango_font_description_free', None, P)
setfont = bind(pango, 'pango_layout_set_font_description', None, P, P)
settext = bind(pango, 'pango_layout_set_text', None, P, S, I)
measure = bind(pango, 'pango_layout_get_size', None, P, P, P)
scratch = bitmap(0, 1, 1)
cr = context(scratch)
layout = bind(pango, 'pango_cairo_create_layout', P, P)(cr)
bind(pango, 'pango_context_set_round_glyph_positions', None, P, I)(
    bind(pango, 'pango_layout_get_context', P, P)(layout), 0)


def width(text, weight):
    style = {400: 'Regular', 500: 'Medium', 600: 'SemiBold', 700: 'Bold', 800: 'ExtraBold'}[weight]
    f = font(f'Ubuntu Sans {style} 100px'.encode())
    setfont(layout, f)
    freefont(f)
    settext(layout, text.encode(), -1)
    w = I()
    measure(layout, c.byref(w), None)
    return w.value / 102400


def export(path, svg):
    src = svg.encode()
    path.with_suffix('.svg').write_bytes(src)
    handle = load(src, len(src), None)
    assert handle
    for kind in ['pdf', 'png']:
        file = path.with_suffix('.' + kind)
        w, h = (594 * 72 / 25.4, 841 * 72 / 25.4) if kind == 'pdf' else (1188, 1682)
        surface = pdf(str(file).encode(), w, h) if kind == 'pdf' else bitmap(0, w, h)
        if kind == "pdf":
            bind(cairo, "cairo_pdf_surface_restrict_to_version", None, P, I)(surface, 0)
        ctx = context(surface)
        assert draw(handle, ctx, (D * 4)(0, 0, w, h), None)
        destroy(ctx)
        if kind == 'png':
            assert png(surface, str(file).encode()) == 0
        finish(surface)
        assert status(surface) == 0
        release(surface)
        if kind == 'pdf':
            data = file.read_bytes()
            assert len(data) < 10_000_000 and data.count(b'/Type /Page ') == 1
            assert b'/FontFile' in data and b'/Subtype /Image' not in data
            bounds = re.search(rb'/MediaBox\s*\[ 0 0 ([\d.]+) ([\d.]+)', data)
            assert bounds and abs(float(bounds[1])-w) < .001 and abs(float(bounds[2])-h) < .001
    unref(handle)
