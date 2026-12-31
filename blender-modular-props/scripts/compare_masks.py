"""Compare aligned binary masks. White = object, black = background."""
import argparse, json
from PIL import Image, ImageChops

def compare(left, right, ignore=None):
    def mask(path):
        with Image.open(path) as im:
            return im.convert("L").point(lambda v: 255 if v >= 128 else 0)
    a,b=mask(left),mask(right)
    if a.size!=b.size:
        raise ValueError("Different camera canvas sizes")
    if ignore:
        skip=mask(ignore)
        if skip.size!=a.size:
            raise ValueError("Ignore mask dimensions differ")
        a,b=[ImageChops.subtract(m,skip) for m in (a,b)]
    area=lambda m:m.histogram()[255]
    if not area(a) or not area(b):
        raise ValueError("Empty foreground")
    extra=ImageChops.subtract(b,a)
    missing=ImageChops.subtract(a,b)
    same=ImageChops.darker(a,b)
    diff=Image.merge("RGB",(extra,same,missing))
    return dict(iou=area(same)/area(ImageChops.lighter(a,b)),extra_px=area(extra),
                missing_px=area(missing),reference_box=a.getbbox(),render_box=b.getbbox()),diff

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for arg in ("reference","render","diff"):p.add_argument(arg)
    p.add_argument("--ignore")
    p.add_argument("--min-iou",type=float)
    args=p.parse_args()
    if args.min_iou is not None and not 0<=args.min_iou<=1:p.error("Expected 0..1")
    result,image=compare(args.reference,args.render,args.ignore)
    image.save(args.diff)
    print(json.dumps(result))
    if args.min_iou is not None and result["iou"]<args.min_iou:raise SystemExit(1)
