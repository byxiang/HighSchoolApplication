from PIL import Image
jobs = [
    ('work/dimg/d4.png', (0, 550, 790, 800), 'work/dimg/v_d4.png', 2.0),
    ('work/dimg/d9.png', (0, 620, 790, 840), 'work/dimg/v_d9.png', 2.0),
    ('work/dimg/d6.png', (0, 90, 790, 400), 'work/dimg/v_d6.png', 2.0),
]
for src, box, out, s in jobs:
    im = Image.open(src)
    print(src, im.size)
    c = im.crop(box)
    c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
    c.save(out)
    print(out, c.size)
