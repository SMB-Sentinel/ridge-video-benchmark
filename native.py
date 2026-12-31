"""Bind Cairo pixel buffers to the native Blood renderer. Linux little endian."""

import ctypes as C
from pathlib import Path

P, U, D, I = C.c_void_p, C.c_uint64, C.c_double, C.c_int
lib = C.CDLL(str(Path(__file__).with_name("ridge.so")))
cairo = C.CDLL("libcairo.so.2")


def bind(name, result, *types):
    fn = getattr(cairo, name)
    fn.restype = result
    fn.argtypes = types
    return fn


surface = bind("cairo_image_surface_create_for_data", P, P, I, I, I, I)
create = bind("cairo_create", P, P)
flush = bind("cairo_surface_flush", None, P)
status = bind("cairo_status", I, P)
destroy = bind("cairo_destroy", None, P)
release = bind("cairo_surface_destroy", None, P)
lib.compose.argtypes = [P, D, D, D, P, U, P, U, P, U]


class Renderer:
    def __init__(self, scene, images):
        self.w, self.h = scene["width"], scene["height"]
        self.buf = C.create_string_buffer(self.w * self.h * 4)
        self.out = surface(self.buf, 0, self.w, self.h, self.w * 4)
        self.ctx = create(self.out)
        self.images = images
        ids, offsets, data = [], [0], []
        for layer, (w, h, pixels) in zip(scene["layers"], images, strict=True):
            ids.append(surface(pixels, 0, w, h, w * 4))
            data.extend(
                [
                    layer["start"],
                    layer["end"],
                    layer.get("fadeIn", 0),
                    layer.get("fadeOut", 0),
                    w,
                    h,
                    ["native", "cover", "contain"].index(layer.get("fit", "native")),
                ]
            )
            for key in layer["keys"]:
                data.extend(
                    [
                        key["frame"],
                        key["x"],
                        key["y"],
                        key.get("scale", 1),
                        key.get("opacity", 1),
                        ["linear", "smooth", "out"].index(key.get("ease", "linear")),
                    ]
                )
            offsets.append(len(data))
        self.ids = (U * len(ids))(*ids)
        self.args = (
            self.ids,
            len(ids),
            (U * len(offsets))(*offsets),
            len(offsets),
            (D * len(data))(*data),
            len(data),
        )

    def frame(self, n):
        if lib.compose(self.ctx, self.w, self.h, n, *self.args) != 1 or status(
            self.ctx
        ):
            raise ValueError(f"native frame {n} failed")
        flush(self.out)
        return self.buf

    def close(self):
        destroy(self.ctx)
        for s in self.ids:
            release(s)
        release(self.out)
